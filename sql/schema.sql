PRAGMA foreign_keys = ON;
CREATE TABLE dim_branch (
 branch_id TEXT PRIMARY KEY, branch_name TEXT NOT NULL, province TEXT NOT NULL
);
CREATE TABLE dim_representative (
 rep_id TEXT PRIMARY KEY, rep_name TEXT NOT NULL,
 branch_id TEXT NOT NULL REFERENCES dim_branch(branch_id)
);
CREATE TABLE dim_vehicle (
 vehicle_key TEXT PRIMARY KEY, make TEXT NOT NULL, model TEXT NOT NULL,
 segment TEXT NOT NULL, fuel_type TEXT NOT NULL
);
CREATE TABLE dim_date (
 date_key TEXT PRIMARY KEY, year INTEGER NOT NULL, quarter INTEGER NOT NULL,
 month INTEGER NOT NULL, month_name TEXT NOT NULL, month_start TEXT NOT NULL
);
CREATE TABLE fact_inventory (
 stock_id TEXT PRIMARY KEY, branch_id TEXT NOT NULL REFERENCES dim_branch(branch_id),
 vehicle_key TEXT NOT NULL REFERENCES dim_vehicle(vehicle_key),
 acquired_date TEXT NOT NULL REFERENCES dim_date(date_key),
 model_year INTEGER NOT NULL,
 acquisition_cost_cents INTEGER NOT NULL CHECK(acquisition_cost_cents > 0),
 reconditioning_cost_cents INTEGER NOT NULL CHECK(reconditioning_cost_cents >= 0),
 listed_price_cents INTEGER NOT NULL CHECK(listed_price_cents > 0)
);
CREATE TABLE fact_sales (
 sale_id TEXT PRIMARY KEY, stock_id TEXT UNIQUE NOT NULL REFERENCES fact_inventory(stock_id),
 branch_id TEXT NOT NULL REFERENCES dim_branch(branch_id),
 rep_id TEXT NOT NULL REFERENCES dim_representative(rep_id),
 vehicle_key TEXT NOT NULL REFERENCES dim_vehicle(vehicle_key),
 sale_date TEXT NOT NULL REFERENCES dim_date(date_key),
 selling_price_cents INTEGER NOT NULL CHECK(selling_price_cents > 0),
 acquisition_cost_cents INTEGER NOT NULL CHECK(acquisition_cost_cents > 0),
 reconditioning_cost_cents INTEGER NOT NULL CHECK(reconditioning_cost_cents >= 0),
 asking_price_cents INTEGER NOT NULL CHECK(asking_price_cents > 0),
 days_to_sell INTEGER NOT NULL CHECK(days_to_sell >= 0)
);
CREATE TABLE fact_target (
 branch_id TEXT NOT NULL REFERENCES dim_branch(branch_id),
 month_start TEXT NOT NULL REFERENCES dim_date(date_key),
 revenue_target_cents INTEGER NOT NULL CHECK(revenue_target_cents > 0),
 unit_target INTEGER NOT NULL CHECK(unit_target > 0),
 PRIMARY KEY(branch_id,month_start)
);
CREATE INDEX ix_sales_date_branch ON fact_sales(sale_date,branch_id);
CREATE INDEX ix_inventory_branch_date ON fact_inventory(branch_id,acquired_date);
CREATE VIEW vw_sales AS
SELECT s.*, b.branch_name, b.province, r.rep_name, v.make, v.model, v.segment,
 (s.selling_price_cents - s.acquisition_cost_cents - s.reconditioning_cost_cents) AS gross_profit_cents,
 (s.asking_price_cents-s.selling_price_cents) AS discount_cents
FROM fact_sales s JOIN dim_branch b USING(branch_id)
JOIN dim_representative r USING(rep_id) JOIN dim_vehicle v USING(vehicle_key);
CREATE VIEW vw_inventory_status AS
SELECT i.*, b.branch_name, v.make, v.model, v.segment, s.sale_date,
 CASE WHEN s.sale_id IS NULL THEN 'In stock' ELSE 'Sold' END status,
 CAST(julianday(COALESCE(s.sale_date,'2026-11-30'))-julianday(i.acquired_date) AS INTEGER) AS days_in_stock
FROM fact_inventory i JOIN dim_branch b USING(branch_id)
JOIN dim_vehicle v USING(vehicle_key) LEFT JOIN fact_sales s USING(stock_id);
