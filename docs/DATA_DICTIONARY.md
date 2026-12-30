# Data dictionary
All dates are ISO (YYYY-MM-DD). Monetary database columns ending in _cents are integer ZAR cents; raw monetary columns use rands. Values are synthetic.

| Table | Key and fields |
|---|---|
| dim_branch | branch_id (PK), branch_name, province |
| dim_representative | rep_id (PK), rep_name (anonymous synthetic identifier), branch_id (FK) |
| dim_vehicle | vehicle_key (PK), make, model, segment, fuel_type |
| dim_date | date_key (PK), year, quarter, month (numeric), month_name, month_start |
| fact_inventory | stock_id (PK), branch_id (FK), vehicle_key (FK), acquired_date (FK), model_year, acquisition_cost_cents, reconditioning_cost_cents, listed_price_cents |
| fact_sales | sale_id (PK), stock_id (unique FK), branch_id (FK), rep_id (FK), vehicle_key (FK), sale_date (FK), selling_price_cents, acquisition_cost_cents, reconditioning_cost_cents, asking_price_cents, days_to_sell |
| fact_target | branch_id + month_start (composite PK), revenue_target_cents, unit_target |
| vw_inventory_status | all inventory fields, branch_name, make, model, segment, sale_date (nullable), status, days_in_stock |

## KPI definitions
- Revenue = sum of completed selling price.
- Vehicle gross profit = selling price minus acquisition and reconditioning cost (no operating expenses).
- Gross margin = vehicle gross profit / revenue (weighted ratio, not mean of individual margins).
- Units sold = number of unique completed sales.
- Average days to sell = mean days from acquisition to completed sale; excludes unsold stock.
- Active stock = vehicles unsold at 2026-11-30.
- Aged stock = active stock whose age exceeds 90 days.
- Inventory capital = acquisition plus reconditioning cost for active stock.
- Target attainment = revenue / simulated target at branch-month grain.
