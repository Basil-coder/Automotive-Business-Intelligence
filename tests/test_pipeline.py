import csv, json, sqlite3, tempfile, unittest
from pathlib import Path
from src.pipeline import build
class TestPipeline(unittest.TestCase):
    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            audit=build(root)
            assert audit['passed']
            self.assertEqual(audit['exact_duplicates_removed'],9)
            self.assertEqual(audit['invalid_sales_quarantined'],3)
            self.assertGreater(audit['branch_codes_normalized'],0)
            self.assertGreater(audit['accepted_sales'],5000)
            with sqlite3.connect(root/'outputs/automotive.db') as c:
                self.assertEqual(c.execute('SELECT COUNT(*) FROM dim_branch').fetchone()[0],6)
                self.assertEqual(c.execute('SELECT COUNT(*) FROM fact_target').fetchone()[0],210)
                self.assertEqual(c.execute('SELECT COUNT(*) FROM fact_sales').fetchone()[0],audit['accepted_sales'])
                self.assertEqual(c.execute('SELECT COUNT(*) FROM vw_inventory_status').fetchone()[0],audit['inventory_units'])
                self.assertEqual(c.execute('SELECT SUM(gross_profit_cents) FROM vw_sales').fetchone()[0],
                    c.execute('SELECT SUM(selling_price_cents-acquisition_cost_cents-reconditioning_cost_cents) FROM fact_sales').fetchone()[0])
                for q in (Path(__file__).resolve().parents[1]/'sql/analysis.sql').read_text().split(';'):
                    if q.strip(): c.execute(q).fetchall()
            first=(root/'data/model/fact_sales.csv').read_bytes()
            self.assertEqual(build(root),audit)
            self.assertEqual((root/'data/model/fact_sales.csv').read_bytes(),first)
if __name__=='__main__': unittest.main()
