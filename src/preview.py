"""Build a static, data-driven portfolio dashboard preview (optional matplotlib)."""
from pathlib import Path
import sqlite3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from pipeline import ROOT

def main():
    with sqlite3.connect(ROOT / "outputs/automotive.db") as conn:
        count, revenue, profit = conn.execute("SELECT COUNT(*), SUM(selling_price_cents)/100.0, SUM(gross_profit_cents)/100.0 FROM vw_sales").fetchone()
        branches = conn.execute("SELECT branch_name, SUM(gross_profit_cents)/100000000.0 FROM vw_sales GROUP BY branch_name ORDER BY 2").fetchall()
        monthly = conn.execute("SELECT substr(sale_date,1,7), SUM(selling_price_cents)/100000000.0 FROM fact_sales GROUP BY 1 ORDER BY 1").fetchall()
        active, aged = conn.execute("SELECT COUNT(*), SUM(days_in_stock>90) FROM vw_inventory_status WHERE status='In stock'").fetchone()
        age = conn.execute("""SELECT CASE WHEN days_in_stock<=30 THEN 0 WHEN days_in_stock<=60 THEN 1 WHEN days_in_stock<=90 THEN 2 ELSE 3 END,COUNT(*) FROM vw_inventory_status WHERE status='In stock' GROUP BY 1 ORDER BY 1""").fetchall()
    bg, panel, ink, subtle, teal, amber = '#101b2b', '#18283b', '#f1f5f9', '#9eb2c7', '#46dec3', '#ffc374'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':ink,'axes.labelcolor':subtle,'xtick.color':subtle,'ytick.color':subtle})
    fig = plt.figure(figsize=(13.6,7.7),facecolor=bg)
    fig.text(.048,.945,'AUTOMOTIVE  /  BUSINESS INTELLIGENCE',fontsize=11,color=teal,weight='bold')
    fig.text(.048,.893,'Dealership performance',fontsize=29,weight='bold')
    fig.text(.95,.915,'JAN 2024 – NOV 2026',ha='right',fontsize=11,color=subtle,weight='bold')
    fig.text(.95,.883,'Synthetic South African dealership group',ha='right',fontsize=10,color=subtle)
    for i,(label,value,detail) in enumerate([
      ('REVENUE',f'R{revenue/1e9:.2f}bn','Completed sales value'),
      ('GROSS PROFIT',f'R{profit/1e6:.2f}m',f'{profit/revenue:.2%} weighted margin'),
      ('UNITS SOLD',f'{count:,}','Completed sales'),
      ('STOCK OVER 90 DAYS',f'{aged:,}',f'{aged/active:.1%} of active inventory')]):
        ax=fig.add_axes([.048+i*.231,.717,.212,.125]); ax.set_facecolor(panel); ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values(): s.set_visible(False)
        ax.text(.06,.77,label,transform=ax.transAxes,fontsize=9,color=subtle,weight='bold')
        ax.text(.06,.36,value,transform=ax.transAxes,fontsize=23,weight='bold',color=amber if i==3 else ink)
        ax.text(.06,.10,detail,transform=ax.transAxes,fontsize=8.5,color=subtle)
    def tidy(ax,title):
        ax.set_facecolor(panel); ax.set_title(title,loc='left',fontsize=12,pad=12,weight='bold')
        for s in ax.spines.values(): s.set_visible(False)
        ax.tick_params(length=0); ax.grid(axis='x' if 'branch' in title else 'y',color='#314256',alpha=.8,linewidth=.6);ax.set_axisbelow(True)
    a=fig.add_axes([.11,.365,.38,.275]); tidy(a,'Gross profit by branch  ·  R million')
    b=a.barh([x[0] for x in branches],[x[1] for x in branches],color=[teal if x==branches[-1] else '#477b91' for x in branches],height=.58)
    a.set_xlim(0,max(x[1] for x in branches)*1.24); a.xaxis.set_major_formatter(FuncFormatter(lambda x,p:f'R{x:.0f}m'))
    a.bar_label(b,fmt='%.1f',color=ink,padding=4,fontsize=9)
    m=fig.add_axes([.575,.365,.375,.275]); tidy(m,'Monthly revenue  ·  R million')
    values=[x[1] for x in monthly]
    m.plot(range(len(monthly)),values,color=teal,linewidth=2);m.fill_between(range(len(monthly)),values,color=teal,alpha=.12)
    m.set_xticks([0,12,24,34],[monthly[i][0] for i in [0,12,24,34]]);m.yaxis.set_major_formatter(FuncFormatter(lambda x,p:f'R{x:.0f}m'))
    m.set_ylim(0,max(values)*1.14)
    stock=fig.add_axes([.11,.11,.38,.16]); tidy(stock,'Active stock by age  ·  units')
    bins=dict(age); bars=stock.bar(['0–30','31–60','61–90','91+'],[bins.get(i,0) for i in range(4)],color=['#477b91']*3+[amber],width=.58)
    stock.bar_label(bars,color=ink,fontsize=9,padding=3);stock.set_ylim(0,max(bins.values())*1.25)
    fig.text(.575,.26,'Management focus',fontsize=12,weight='bold')
    fig.text(.575,.215,'Centurion has the strongest gross profit.',fontsize=10.5,color=ink)
    fig.text(.575,.174,'Review margin performance against Midrand.',fontsize=10.5,color=subtle)
    fig.text(.575,.133,f'{aged:,} unsold vehicles exceed 90 days in stock.',fontsize=10.5,color=amber)
    fig.text(.048,.043,'SQL + PYTHON  /  Reproducible analytical preview — not a Power BI screenshot',fontsize=9,color=subtle)
    dest=ROOT/'docs/images/dashboard-preview.png';dest.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(dest,dpi=120,facecolor=bg);plt.close(fig)
    print(dest)
if __name__=='__main__': main()
