# Power BI Desktop build and refresh guide

The [completed PBIX report](../report/Automotive-Business-Intelligence.pbix) is included. Open it in Power BI Desktop on Windows. This guide describes the model and can also be used to rebuild from generated CSVs. Before refreshing on a different PC, adjust the CSV paths in Power Query to the generated data/model folder. Some example measure names in this guide differ from the report (e.g. Revenue ZAR corresponds to Total Revenue).

## 1. Load the model
Use Get data > Text/CSV for these seven files in data/model: dim_branch, dim_date, dim_vehicle, dim_representative, fact_sales, fact_target and vw_inventory_status. Do not import fact_inventory alongside the snapshot for this report; that table exists in the database for lineage and historical analysis.

Rename each query to its exact CSV stem. Set all dates to Date (including nullable sale_date in the snapshot), all cents and count fields to Whole number, and IDs/status to Text. Mark dim_date as the date table using date_key. Create the following one-to-many relationships, single-direction from dimensions to facts. Delete any wrong auto-detected relationships.

| One-side | Many-side |
|---|---|
| dim_date[date_key] | fact_sales[sale_date] |
| dim_date[date_key] | fact_target[month_start] |
| dim_branch[branch_id] | fact_sales[branch_id] |
| dim_branch[branch_id] | fact_target[branch_id] |
| dim_branch[branch_id] | vw_inventory_status[branch_id] |
| dim_vehicle[vehicle_key] | fact_sales[vehicle_key] |
| dim_vehicle[vehicle_key] | vw_inventory_status[vehicle_key] |
| dim_representative[rep_id] | fact_sales[rep_id] |

Do not connect dim_branch to dim_representative in this Power BI model (to avoid an ambiguous filter path), or dim_date to the snapshot (which is fixed as of 2026-11-30). In the target page filter date only by full year/month periods; daily selection would omit monthly target rows.

## 2. Measures
Create each as a separate New measure. Format money as ZAR, margin and attainment as percentages, counts as whole numbers.

```dax
Revenue ZAR = DIVIDE(SUM(fact_sales[selling_price_cents]), 100)

Units Sold = COUNTROWS(fact_sales)

Gross Profit ZAR =
DIVIDE(
    SUM(fact_sales[selling_price_cents])
    - SUM(fact_sales[acquisition_cost_cents])
    - SUM(fact_sales[reconditioning_cost_cents]), 100
)

Gross Margin % = DIVIDE([Gross Profit ZAR], [Revenue ZAR])

Average Days to Sell = AVERAGE(fact_sales[days_to_sell])

Revenue Target ZAR = DIVIDE(SUM(fact_target[revenue_target_cents]), 100)

Revenue Attainment % = DIVIDE([Revenue ZAR], [Revenue Target ZAR])

Units Target = SUM(fact_target[unit_target])

Active Stock =
CALCULATE(COUNTROWS(vw_inventory_status), vw_inventory_status[status] = "In stock")

Aged Stock =
CALCULATE([Active Stock], vw_inventory_status[days_in_stock] > 90)

Aged Stock % = DIVIDE([Aged Stock], [Active Stock])

Active Inventory Cost ZAR =
CALCULATE(
    DIVIDE(
        SUM(vw_inventory_status[acquisition_cost_cents]) +
        SUM(vw_inventory_status[reconditioning_cost_cents]), 100
    ),
    vw_inventory_status[status] = "In stock"
)

Aged Inventory Cost ZAR =
CALCULATE([Active Inventory Cost ZAR], vw_inventory_status[days_in_stock] > 90)
```

Create this calculated column on vw_inventory_status:
```dax
Age Band = SWITCH(TRUE(),
    vw_inventory_status[days_in_stock] <= 30, "0-30",
    vw_inventory_status[days_in_stock] <= 60, "31-60",
    vw_inventory_status[days_in_stock] <= 90, "61-90",
    "91+"
)
```

## 3. Build pages
- Executive overview: revenue, gross profit, margin, units, monthly revenue trend, branch profit bar chart. Branch/year filters.
- Branch performance: month-level target and actual comparison, attainment, matrix of branch profitability. Use complete month filters.
- Stock risk: active stock, aged inventory cost, ageing bands by branch, stock detail table. Label fixed snapshot date and filter status to In stock. Branch and segment filters only.
- Sales team: representative units, gross profit and days to sell. Branch filter; use measures in table visuals, not implicit sums of price fields.

For visuals involving targets, do not slice by vehicle, representative or segment; the target is not defined at those grains.

## 4. Acceptance checks
With no filters the expected KPIs are 7,219 sales, R1,882,771,714.43 revenue, R174,968,725.60 gross profit, 9.29% gross margin, 730 active stock and 286 aged stock. Cross-check branch and target visuals against the SQL exports in outputs.
Save the report as Automotive-Business-Intelligence.pbix and capture page screenshots for the README.
