# Portfolio and interview talking points

## 60-second overview

I developed an end-to-end business intelligence case study for a fictional South African used-car dealership group. I used a reproducible Python ETL pipeline to clean and validate synthetic data, then created SQL analytical queries for branch profitability, targets, stock ageing and salesperson performance. I built an interactive Power BI report with four pages and DAX KPIs. I reconciled the displayed results against SQL, including filtered examples for Hatchbacks and Durban. The report shows how a business could investigate profitability and capital tied up in aged stock rather than simply looking at sales volume.

## Technical decisions to explain

- **Model grain:** One row per completed sale, one row per stock unit and one row per branch/month target. Separate facts avoid multiplying rows when comparing aggregates.
- **Data quality:** The pipeline handles nine exact duplicates and quarantines three intentionally invalid sales. It normalises inconsistent branch codes and performs five integrity/reconciliation checks.
- **DAX:** The weighted margin divides total gross profit by total revenue rather than averaging individual margins. Integer cents preserve exact arithmetic in the SQL model.
- **Filtering:** Shared branch, date, vehicle and representative dimensions support slice-and-dice without a direct relationship between fact tables. The inventory snapshot deliberately has no year slicer.
- **Validation:** Compare totals and filtered contexts against SQL; test reproducibility and check the PBIX report definitions in CI.
- **Business impact:** In this simulated scenario, Centurion generated the highest vehicle gross profit; Midrand had a notably lower margin. Aged stock represented R69.17m in direct inventory cost on the snapshot date.

## Strong follow-up questions

- Why does higher sales volume not always mean higher profit?
- Why should the target comparison use branch-month grain?
- How would you prioritise ageing inventory and test whether a proposed intervention improves margin?
- How would you extend a snapshot model into a historical stock-turn dashboard?
- How would you validate a forecasting experiment on a chronological holdout?

The conclusions are based entirely on synthetic data. Describe them as a portfolio case study, not real-world realised business improvements.

## CV project description

Automotive Business Intelligence — Python, SQL, Power BI, DAX. Developed a reproducible ETL and dimensional analytical model spanning 7,949 synthetic stock units and 7,219 completed sales across six branches. Built a four-page interactive Power BI report covering profitability, target attainment, aged inventory and representative performance; reconciled KPIs with SQL and automated data and report structure checks in GitHub Actions.
