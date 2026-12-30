"""Execute the checked-in SQL queries and export named analysis tables."""
from pathlib import Path
import sqlite3
from pipeline import ROOT, write_csv
def analyze(root=ROOT):
    queries=(ROOT/'sql/analysis.sql').read_text().split(';')
    names=['branch_profitability','monthly_target_attainment','inventory_aging','rep_performance']
    with sqlite3.connect(root/'outputs/automotive.db') as c:
        for name,query in zip(names,(q for q in queries if q.strip()),strict=True):
            cur=c.execute(query)
            rows=cur.fetchall()
            write_csv(root/'outputs'/f'{name}.csv',[x[0] for x in cur.description],rows)
            print(f'{name}: {len(rows)} rows')
if __name__=='__main__': analyze()
