-- Revenue, gross profit and margin by branch (ZAR, excluding overhead and tax).
SELECT branch_name, COUNT(*) AS units_sold,
 ROUND(SUM(selling_price_cents)/100.0,2) AS revenue_zar,
 ROUND(SUM(gross_profit_cents)/100.0,2) AS gross_profit_zar,
 ROUND(100.0*SUM(gross_profit_cents)/NULLIF(SUM(selling_price_cents),0),2) AS gross_margin_pct
FROM vw_sales GROUP BY branch_name ORDER BY gross_profit_zar DESC;

-- Monthly sales and targets. Join at matching grain to avoid multiplication.
WITH actual AS (
 SELECT branch_id, substr(sale_date,1,7)||'-01' AS month_start,
 COUNT(*) AS units, SUM(selling_price_cents) AS revenue
 FROM fact_sales GROUP BY branch_id,month_start)
SELECT t.month_start,b.branch_name,COALESCE(a.units,0) AS actual_units,t.unit_target,
 ROUND(COALESCE(a.revenue,0)/100.0,2) AS revenue_zar,
 ROUND(t.revenue_target_cents/100.0,2) AS target_zar,
 ROUND(100.0*COALESCE(a.revenue,0)/t.revenue_target_cents,2) AS attainment_pct
FROM fact_target t JOIN dim_branch b USING(branch_id)
LEFT JOIN actual a ON a.branch_id=t.branch_id AND a.month_start=t.month_start
ORDER BY t.month_start,b.branch_name;

-- Age bands for current unsold stock, as at 2026-11-30.
SELECT branch_name,
 CASE WHEN days_in_stock<=30 THEN '0-30' WHEN days_in_stock<=60 THEN '31-60'
 WHEN days_in_stock<=90 THEN '61-90' ELSE '91+' END AS age_band,
 COUNT(*) AS units, ROUND(SUM(acquisition_cost_cents+reconditioning_cost_cents)/100.0,2) AS stock_cost_zar
FROM vw_inventory_status WHERE status='In stock'
GROUP BY branch_name,age_band ORDER BY branch_name, MIN(days_in_stock);

-- Sales representative performance within branch.
SELECT branch_name,rep_name,COUNT(*) AS units,
 ROUND(SUM(selling_price_cents)/100.0,2) AS revenue_zar,
 ROUND(SUM(gross_profit_cents)/100.0,2) AS gross_profit_zar,
 DENSE_RANK() OVER(PARTITION BY branch_name ORDER BY SUM(gross_profit_cents) DESC) AS profit_rank
FROM vw_sales GROUP BY branch_name,rep_name ORDER BY branch_name,profit_rank;
