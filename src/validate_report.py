"""Inspect the published PBIX's report definitions; no Power BI runtime required.

This is a structural test, not an execution of the compressed semantic model.
It checks package integrity, expected pages, visual types and field bindings.
"""
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "report" / "Automotive-Business-Intelligence.pbix"

EXPECTED = {
    "Automotive Business Intelligence | Executive Overview": {
        "cardVisual": {"Total Revenue", "Total Gross Profit", "Gross Profit Margin", "Units Sold", "Average Selling Price"},
        "clusteredBarChart": {"branch_name", "Total Gross Profit"},
        "lineChart": {"month_start", "Total Revenue"},
        "slicer": {"year", "branch_name"},
    },
    "Branch Performance": {
        "cardVisual": {"Total Revenue", "Revenue Target", "Revenue Attainment", "Revenue Variance"},
        "clusteredColumnChart": {"branch_name", "Total Revenue", "Revenue Target"},
        "pivotTable": {"branch_name", "Revenue Attainment", "Total Revenue", "Gross Profit Margin", "Revenue Variance", "Revenue Target"},
        "slicer": {"year"},
    },
    "Inventory Analysis": {
        "cardVisual": {"Active Stock", "Aged Stock", "Aged Stock Percentage", "Active Inventory Cost"},
        "clusteredColumnChart": {"Age Band", "Active Stock"},
        "barChart": {"branch_name", "Aged Inventory Cost"},
        "slicer": {"branch_name", "segment"},
    },
    "Sales Representative Performance": {
        "barChart": {"rep_name", "Total Gross Profit", "Units Sold"},
        "pivotTable": {"rep_name", "Total Gross Profit", "Units Sold", "Total Revenue", "Average Profit per Sale", "Average Days to Sell"},
        "slicer": {"branch_name", "year"},
    },
}

def validate_report(path=REPORT):
    """Raise AssertionError for an invalid report structure; return a page summary."""
    summary = {}
    with ZipFile(path) as z:
        corrupt = z.testzip()
        assert corrupt is None, f"Corrupt ZIP entry: {corrupt}"
        assert "DataModel" in z.namelist(), "Missing embedded semantic model"
        for name in z.namelist():
            if not name.startswith("Report/definition/pages/") or not name.endswith("/page.json"):
                continue
            page = json.loads(z.read(name))
            title = page["displayName"]
            base = name.rsplit("/", 1)[0] + "/visuals/"
            fields = {}
            count = 0
            for visual_file in z.namelist():
                if not visual_file.startswith(base) or not visual_file.endswith("/visual.json"):
                    continue
                visual = json.loads(z.read(visual_file))["visual"]
                count += 1
                bound = fields.setdefault(visual["visualType"], set())
                for role in visual.get("query", {}).get("queryState", {}).values():
                    for projection in role.get("projections", []):
                        ref = projection.get("queryRef", "")
                        if ref:
                            bound.add(ref.split(".", 1)[-1])
            assert title in EXPECTED, f"Unexpected report page: {title}"
            for kind, expected_fields in EXPECTED[title].items():
                assert expected_fields <= fields.get(kind, set()), (title, kind, expected_fields - fields.get(kind, set()))
            if title == "Inventory Analysis":
                assert "year" not in fields.get("slicer", set()), "Fixed inventory snapshot cannot use a year slicer"
            summary[title] = {"visual_count": count, "visual_types": sorted(fields)}
    assert set(summary) == set(EXPECTED), f"Unexpected page set: {set(summary)}"
    return summary

if __name__ == "__main__":
    print(json.dumps(validate_report(), indent=2))
