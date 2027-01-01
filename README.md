# Automotive Business Intelligence

[![Validate data pipeline](https://github.com/Basil-coder/Automotive-Business-Intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/Basil-coder/Automotive-Business-Intelligence/actions/workflows/ci.yml)

A portfolio case study for a fictional South African used-car dealership group. The project converts raw synthetic dealership transactions into a validated relational analytics model and answers business questions about profitability, targets, stock ageing and representative performance.

**Status:** Core end-to-end business intelligence project complete — reproducible ETL, SQL analytics, and a four-page native Power BI Desktop report with validated KPI evidence. Forecasting remains an optional extension.

> All records and findings are synthetic; the project does not use actual Auto Pedigree data. Brand/model names are illustrative. The reporting cutoff is 30 November 2026. Currency is ZAR, simulated amounts exclude taxes and gross profit excludes overhead. Monetary values in the database are integer cents for exact arithmetic.

## Native Power BI report

**[Download the Power BI report (.pbix)](report/Automotive-Business-Intelligence.pbix)** · [Report validation](docs/REPORT_VALIDATION.md) · [Interview talking points](docs/INTERVIEW_GUIDE.md)

![Executive Overview, Power BI Desktop](docs/images/power-bi/executive-overview.png)

| Report page | Analysis |
|---|---|
| [Executive Overview](docs/images/power-bi/executive-overview.png) | Revenue, gross profit, margin, sales volume, average selling price, monthly trend and branch profit |
| [Branch Performance](docs/images/power-bi/branch-performance.png) | Actual revenue against targets, attainment, variance and branch matrix |
| [Inventory Analysis](docs/images/power-bi/inventory-analysis.png) | Active stock, ageing, capital tied up and segment/branch slicers |
| [Sales Representative Performance](docs/images/power-bi/representative-performance.png) | Profit and units per representative, productivity matrix and branch/year filters |

These are real screenshots of the report built in Power BI Desktop. The inventory screenshot and saved report page demonstrate a Hatchback filter; the salesperson page demonstrates a Durban filter. Clear the slicers for unfiltered results.

Open the PBIX in Power BI Desktop on Windows. Download rather than trying to preview the binary in GitHub. The report contains an embedded model; before refreshing on a different machine, generate the local CSVs and update any source paths in Power Query.

A separate [Python-generated dashboard preview](docs/images/dashboard-preview.png) is available for comparison.

## Business questions
- Which branches generate the most gross profit and the strongest margin?
- Are branches achieving their monthly unit and revenue targets?
- How much acquisition and reconditioning cost is tied up in aged stock?
- Which representatives contribute the most gross profit within each branch?

## Run locally (Python 3.11+)
No third-party Python packages or database server required.

```powershell
python src/pipeline.py
python src/analyze.py
python -m unittest discover -s tests -v
```

Generated raw/model CSVs and the SQLite database are excluded from Git to avoid duplicate artifacts; running the commands creates them. The small analytical outputs are checked in for reviewer convenience. To regenerate the optional preview, install Matplotlib and run `python src/preview.py` after the pipeline.

The build is deterministic (fixed seed and cutoff). It regenerates the demo data and database, so never put actual business data into its generated paths. To inspect the SQLite database, open `outputs/automotive.db` in a SQLite-compatible database client. SQL Server/T-SQL is not required in this phase.

## Data flow
```mermaid
flowchart LR
    A[Deterministic synthetic raw CSVs] --> B[Python ETL]
    B --> C[Clean and validate]
    C --> D[SQLite relational model]
    C --> E[Quarantined sales and audit]
    D --> F[SQL analytical exports]
    D --> G[Power BI-ready CSVs]
    G --> H[Native Power BI report]
```

## Model
| Table | Grain |
|---|---|
| dim_branch | One dealership branch |
| dim_vehicle | One vehicle make/model variant |
| dim_representative | One synthetic salesperson |
| dim_date | One calendar day |
| fact_inventory | One vehicle stock unit |
| fact_sales | One completed vehicle sale; at most one per stock unit |
| fact_target | One branch/month target |
| vw_inventory_status | One stock unit, with sale status and age at reporting cutoff |

Stock units are assigned unique synthetic IDs, not real VINs. Inventory snapshot age is acquisition-to-sale if sold, or acquisition-to-cutoff if unsold. Financing, returns, transfers, commission and other overhead are outside this model's scope. Targets and branch performance patterns are simulated, not evidence about real dealerships.

## Key findings

| KPI | Synthetic case-study result |
|---|---:|
| Revenue | R1.883 billion |
| Vehicle gross profit | R174.97 million |
| Weighted gross margin | 9.29% |
| Revenue target | R1.576 billion |
| Revenue attainment | 119.44% |
| Positive revenue variance | R306.48 million |
| Active stock | 730 vehicles |
| Aged stock (>90 days) | 286 vehicles |
| Capital tied up in aged stock | R69.17 million |

Centurion led gross profit despite Pretoria selling more units. Midrand had the lowest gross margin. Aged inventory accounts for 39.18% of active stock. See [initial findings](docs/INITIAL_FINDINGS.md) for interpretation and caveats.

## Verified build
- 7,949 acquired stock units; 7,219 completed sales; 730 unsold units.
- 6 branches, 36 synthetic representatives, 12 vehicle variants.
- 9 exact duplicate sales dropped, 3 invalid records quarantined, 345 inconsistent branch codes normalized.
- All 5 reconciliation/integrity checks passed.
- End-to-end test verifies the row counts, gross profit reconciliation, SQL execution and reproducibility.
- PBIX structural test validates package integrity, all four report pages, 29 visuals and expected field bindings. Screenshot KPIs were reconciled to the SQL extracts; automated tests do not run the native Power BI semantic engine.

## Repository structure
- `src/pipeline.py`: synthetic source generator, ETL, quality controls and exports.
- `src/analyze.py`: runs the SQL analyses and exports analytical CSVs.
- `src/preview.py`: optional Matplotlib dashboard preview generator.
- `src/validate_report.py`: structural verification of the PBIX package and visual bindings.
- `sql/schema.sql`: relational schema, integrity constraints, indexes and analytical views.
- `sql/analysis.sql`: branch, month, inventory and salesperson analysis.
- `data/raw/`: generated source CSVs, including deliberately injected quality problems.
- `data/model/`: generated clean Power BI CSVs.
- `outputs/`: quality audit, rejected records and query outputs; the SQLite database is generated locally.
- `report/`: native Power BI Desktop report (.pbix).
- `docs/`: screenshots, data dictionary, findings, Power BI setup, validation and interview guide.
- `tests/`: ETL integration and Power BI report structure tests.
- `.github/workflows/ci.yml`: GitHub Actions test workflow (runs after upload).

## Next steps
- Optional forecasting extension: evaluate baseline monthly revenue forecasts with a chronological holdout and report forecast error.
- Presentation refinements: display exact units sold without abbreviation, apply ZAR and percentage formatting consistently to every card and matrix, and improve the readability of chart titles.

Portfolio author: Basil Paynter.
