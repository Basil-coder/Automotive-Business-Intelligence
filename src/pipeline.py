"""Deterministic synthetic dealership ETL. Python standard library only."""
from pathlib import Path
from datetime import date, timedelta
import argparse, calendar, csv, json, random, sqlite3, collections
from decimal import Decimal, ROUND_HALF_UP
ROOT = Path(__file__).resolve().parents[1]
START = date(2024,1,1)
AS_OF = date(2026,11,30)
SEED = 20261230
BRANCHES = [
 ('PTA','Pretoria','Gauteng'),('CEN','Centurion','Gauteng'),('MID','Midrand','Gauteng'),
 ('JHB','Johannesburg','Gauteng'),('DBN','Durban','KwaZulu-Natal'),('CPT','Cape Town','Western Cape')]
VEHICLES = [
 ('V01','Toyota','Corolla','Sedan','Petrol',195000),('V02','Volkswagen','Polo','Hatchback','Petrol',185000),
 ('V03','Suzuki','Swift','Hatchback','Petrol',145000),('V04','Toyota','Fortuner','SUV','Diesel',390000),
 ('V05','Ford','Ranger','Bakkie','Diesel',365000),('V06','Hyundai','i20','Hatchback','Petrol',170000),
 ('V07','Kia','Sportage','SUV','Petrol',285000),('V08','Nissan','NP200','Bakkie','Petrol',150000),
 ('V09','Renault','Duster','SUV','Diesel',220000),('V10','Honda','Civic','Sedan','Petrol',245000),
 ('V11','Toyota','Hilux','Bakkie','Diesel',410000),('V12','Mazda','CX-5','SUV','Petrol',310000)]
def cents(value):
    return int((Decimal(str(value))*100).quantize(Decimal('1'), rounding=ROUND_HALF_UP))
def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(fields); w.writerows(rows)
def read_csv(path):
    with path.open(newline='',encoding='utf-8') as f: return list(csv.DictReader(f))
def generate(raw):
    rng=random.Random(SEED)
    write_csv(raw/'branches.csv',['branch_id','branch_name','province'],BRANCHES)
    reps=[(f'{b}{i:02}',f'Representative {b}-{i}',b) for b,_,_ in BRANCHES for i in range(1,7)]
    write_csv(raw/'representatives.csv',['rep_id','rep_name','branch_id'],reps)
    write_csv(raw/'vehicles.csv',['vehicle_key','make','model','segment','fuel_type'],[v[:-1] for v in VEHICLES])
    inventory=[]; sales=[]; targets=[]
    month=START; idx=0
    weights=[1.2,1.15,1.0,1.18,.85,1.05]
    while month<=AS_OF:
        year,m=month.year,month.month
        for bidx,(b,_,_) in enumerate(BRANCHES):
            growth=1 + (year-2024)*.09
            season=1.18 if m in (3,9,11,12) else .86 if m in (1,2) else 1
            count=rng.randint(24,38)
            count=round(count*weights[bidx]*growth*season)
            targets.append((b,month.isoformat(),int(26*weights[bidx]*growth*season*240000),round(26*weights[bidx]*growth*season)))
            for _ in range(count):
                idx+=1; stock=f'STK{idx:06d}'
                acquired=month+timedelta(days=rng.randrange(calendar.monthrange(year,m)[1]))
                vehicle=rng.choices(VEHICLES,weights=[11,15,13,7,8,11,7,6,7,3,7,5])[0]
                key,*_,base=vehicle
                cost=round(base*rng.uniform(.79,1.13),2)
                recon=round(rng.uniform(1800,15500),2)
                markup=rng.uniform(.07,.20) + [.035,.045,-.015,.01,-.01,.005][bidx]
                asking=round((cost+recon)*(1+markup),2)
                # Slow stock and discounts intentionally vary by branch and vehicle segment.
                delay=max(3,round(rng.lognormvariate(3.55+[0,-.18,.23,0,.10,.12][bidx],.65)))
                sold=acquired+timedelta(days=delay)
                model_year=year-rng.randint(1,8)
                inventory.append((stock,(' '+b.lower()+' ') if idx%23==0 else b,key,acquired.isoformat(),model_year,cost,recon,asking))
                if sold<=AS_OF and rng.random()<.96:
                    discount=rng.uniform(0,.075) + (.045 if delay>90 else 0)
                    price=round(asking*(1-discount),2)
                    rep=f'{b}{rng.randint(1,6):02}'
                    sales.append((f'SALE{idx:06d}',stock,rep,sold.isoformat(),price))
        month=date(year+(m==12),1 if m==12 else m+1,1)
    # Identical source duplicates and intentionally invalid sale records demonstrate audit controls.
    sales.extend(sales[:9])
    sales.extend([('ERR001','NOTFOUND','PTA01','2025-01-01',100000),
                  ('ERR002',inventory[-1][0],'PTA01','2020-01-01',150000),
                  ('ERR003',inventory[-2][0],'INVALID','2026-11-30',-100)])
    write_csv(raw/'inventory.csv',['stock_id','branch_id','vehicle_key','acquired_date','model_year','acquisition_cost','reconditioning_cost','listed_price'],inventory)
    write_csv(raw/'sales.csv',['sale_id','stock_id','rep_id','sale_date','selling_price'],sales)
    write_csv(raw/'targets.csv',['branch_id','month_start','revenue_target','unit_target'],targets)
def build(root=ROOT):
    raw=root/'data/raw'; model=root/'data/model'; out=root/'outputs'
    for p in [raw,model,out]: p.mkdir(parents=True,exist_ok=True)
    generate(raw)
    db=out/'automotive.db'; db.unlink(missing_ok=True)
    connection=sqlite3.connect(db); connection.executescript((ROOT/'sql/schema.sql').read_text())
    def insert(table, rows):
        if rows: connection.executemany(f"INSERT INTO {table} VALUES ({','.join('?' for _ in rows[0])})",rows)
    insert('dim_branch',[tuple(r.values()) for r in read_csv(raw/'branches.csv')])
    insert('dim_representative',[tuple(r.values()) for r in read_csv(raw/'representatives.csv')])
    insert('dim_vehicle',[tuple(r.values()) for r in read_csv(raw/'vehicles.csv')])
    dates=[]; day=START
    while day<=AS_OF:
        dates.append((day.isoformat(),day.year,(day.month-1)//3+1,day.month,calendar.month_name[day.month],day.replace(day=1).isoformat()))
        day+=timedelta(days=1)
    insert('dim_date',dates)
    inv={}
    normalized=0
    for r in read_csv(raw/'inventory.csv'):
        branch=r['branch_id'].strip().upper()
        normalized+=branch!=r['branch_id']
        item=(r['stock_id'],branch,r['vehicle_key'],r['acquired_date'],int(r['model_year']),cents(r['acquisition_cost']),cents(r['reconditioning_cost']),cents(r['listed_price']))
        inv[item[0]]=item
    insert('fact_inventory',list(inv.values()))
    reps={r['rep_id']:r['branch_id'] for r in read_csv(raw/'representatives.csv')}
    rows=[]; seen={}; sold=set(); rejected=[]; duplicates=0
    for r in read_csv(raw/'sales.csv'):
        sid=r['sale_id']; stock=r['stock_id']; rep=r['rep_id']; d=r['sale_date']
        if sid in seen and r==seen[sid]: duplicates+=1; continue
        reason=None
        if sid in seen: reason='conflicting_sale_id'
        elif stock not in inv: reason='unknown_stock_id'
        else:
            _,b,key,acq,_,cost,recon,asking=inv[stock]
            if not acq<=d<=AS_OF.isoformat(): reason='sale_date_outside_valid_range'
            elif cents(r['selling_price'])<=0: reason='nonpositive_selling_price'
            elif reps.get(rep)!=b: reason='invalid_representative_branch'
            elif stock in sold: reason='stock_already_sold'
        if reason: rejected.append((*r.values(),reason)); continue
        seen[sid]=r; sold.add(stock)
        rows.append((sid,stock,b,rep,key,d,cents(r['selling_price']),cost,recon,asking,(date.fromisoformat(d)-date.fromisoformat(acq)).days))
    insert('fact_sales',rows)
    insert('fact_target',[(r['branch_id'],r['month_start'],cents(r['revenue_target']),int(r['unit_target'])) for r in read_csv(raw/'targets.csv')])
    connection.commit()
    write_csv(out/'rejected_sales.csv',['sale_id','stock_id','rep_id','sale_date','selling_price','reason'],rejected)
    checks={}
    checks['foreign_key_violations']=len(connection.execute('PRAGMA foreign_key_check').fetchall())
    checks['sales_inventory_mismatch']=connection.execute('''SELECT COUNT(*) FROM fact_sales s JOIN fact_inventory i USING(stock_id)
      WHERE s.branch_id<>i.branch_id OR s.vehicle_key<>i.vehicle_key OR s.acquisition_cost_cents<>i.acquisition_cost_cents
      OR s.reconditioning_cost_cents<>i.reconditioning_cost_cents OR s.asking_price_cents<>i.listed_price_cents
      OR s.sale_date<i.acquired_date''').fetchone()[0]
    checks['rep_branch_mismatch']=connection.execute('SELECT COUNT(*) FROM fact_sales s JOIN dim_representative r USING(rep_id) WHERE s.branch_id<>r.branch_id').fetchone()[0]
    checks['sales_source_reconciliation_error']=len(read_csv(raw/'sales.csv'))-len(rows)-duplicates-len(rejected)
    checks['inventory_partition_error']=len(inv)-len(rows)-connection.execute("SELECT COUNT(*) FROM vw_inventory_status WHERE status='In stock'").fetchone()[0]
    for t in ('dim_branch','dim_representative','dim_vehicle','dim_date','fact_inventory','fact_sales','fact_target','vw_inventory_status'):
        cur=connection.execute(f'SELECT * FROM {t}')
        write_csv(model/f'{t}.csv',[x[0] for x in cur.description],cur.fetchall())
    audit={'as_of':AS_OF.isoformat(),'seed':SEED,'synthetic':True,'inventory_units':len(inv),'accepted_sales':len(rows),
           'raw_sales':len(read_csv(raw/'sales.csv')),'exact_duplicates_removed':duplicates,'invalid_sales_quarantined':len(rejected),
           'branch_codes_normalized':normalized,'checks':checks,'passed':all(v==0 for v in checks.values())}
    (out/'quality_report.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8')
    if not audit['passed']: raise RuntimeError(audit)
    connection.close()
    return audit
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--root',type=Path,default=ROOT)
    print(json.dumps(build(parser.parse_args().root),indent=2))
