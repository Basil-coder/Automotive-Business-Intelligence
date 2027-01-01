# Power BI report validation

Artifact: [Automotive-Business-Intelligence.pbix](../report/Automotive-Business-Intelligence.pbix).

The report was created in Power BI Desktop. It uses seven imported analytical tables and four report pages. The Python verification checks the saved PBIX archive, existence of its embedded DataModel, 29 visual definitions, expected visual types, fields and the absence of a year slicer on the fixed-date inventory page. It does not execute DAX in the native Power BI engine or independently inspect the binary semantic model relationships.

## Evidence reconciliation

Currency is ZAR. The full dataset is synthetic.

| KPI | SQL result | Power BI evidence |
|---|---:|---|
| Total revenue | R1,882,771,714.43 | R1.88bn on executive card; exact branch matrix total |
| Gross profit | R174,968,725.60 | R174.97m |
| Gross margin | 9.2931% | 9.29% |
| Units sold | 7,219 | Rounded to 7K on executive card |
| Average selling price | R260,807.83 | R260.81k |
| Revenue target | R1,576,296,027.00 | R1.58bn; exact branch matrix total |
| Revenue attainment | 119.4428% | 119.44% |
| Revenue variance | R306,475,687.43 | R306.48m |
| Active stock (all segments) | 730 | Earlier unfiltered build check; clear slicers in current report |
| Aged stock (all segments) | 286 | Earlier unfiltered build check; clear slicers in current report |
| Active inventory cost (all segments) | R172,237,392.77 | Earlier unfiltered build check; clear slicers in current report |
| Aged stock direct cost (all segments) | R69,174,093.69 | SQL baseline; aged cost measure bound to chart |

## Saved interactive filter tests

The report was intentionally delivered with two pages showing filtered examples. Screenshots and SQL results agree.

| Filtered context | SQL result | Screenshot |
|---|---:|---|
| Hatchback active stock | 284 | 284 |
| Hatchback aged stock | 105 | 105 |
| Hatchback aged stock percentage | 36.97% | 36.97% |
| Hatchback active inventory cost | R48,602,758.14 | R48.60m |
| Durban units sold | 938 | 938 |
| Durban revenue | R240,998,047.61 | R240,998,047.61 |
| Durban gross profit | R17,596,279.55 | R17,596,279.55 |
| Durban average days to sell | 46.2495 | 46.25 |

Clear the segment slicer on Inventory Analysis and the branch slicer on Sales Representative Performance to restore all segments and all branches.

## Local checks

Run:
```powershell
python src/pipeline.py
python src/analyze.py
python src/validate_report.py
python -m unittest discover -s tests -v
```

The native PBIX is preserved exactly as supplied by the report author. Theme colours, visible formatting and filters are editable in Power BI Desktop.

## Limitations and refinements

- All records and results are simulated, not operational data from a real dealership.
- Gross profit is vehicle-level revenue less direct acquisition/reconditioning cost; it is not net company profit.
- The inventory snapshot is fixed at 30 November 2026; it is not a historical inventory series.
- Revenue target is at branch-month grain; avoid slicers below that grain when interpreting actual-versus-target values.
- Minor presentation improvements remain: exact units display, consistent currency/percentage styling, and title contrast on the ageing visual.
- Automation verifies report structure and SQL data; it does not recalculate PBIX measures in Power BI Desktop.
