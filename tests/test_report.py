import unittest
from src.validate_report import validate_report

class TestPowerBIReport(unittest.TestCase):
    def test_report_definition(self):
        report = validate_report()
        self.assertEqual(len(report), 4)
        self.assertEqual(sum(page["visual_count"] for page in report.values()), 29)

if __name__ == "__main__":
    unittest.main()
