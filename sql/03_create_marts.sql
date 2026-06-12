-- =========================================================
-- MART: DAILY SALES
-- =========================================================

CREATE OR REPLACE VIEW mart.daily_sales AS
WITH check_level AS (
    SELECT
        dd.date_value AS accounting_date,
        fs.check_number,
        SUM(fs.amount_discounted) AS check_revenue,
        MAX(fs.guest_count) AS check_guests
    FROM dwh.fact_sales fs
    JOIN dwh.dim_date dd
        ON fs.date_id = dd.date_id
    GROUP BY
        dd.date_value,
        fs.check_number
)
SELECT
    accounting_date,
    SUM(check_revenue) AS revenue,
    COUNT(*) AS checks_count,
    SUM(check_guests) AS guests_count,
    SUM(check_revenue) / NULLIF(COUNT(*), 0) AS avg_check,
    SUM(check_revenue) / NULLIF(SUM(check_guests), 0) AS avg_guest_check
FROM check_level
GROUP BY accounting_date;


-- =========================================================
-- MART: PLAN VS FACT DAILY
-- =========================================================

CREATE OR REPLACE VIEW mart.plan_vs_fact_daily AS
SELECT
    dd.date_value AS accounting_date,
    fp.plan_total_amount,
    COALESCE(ds.revenue, 0) AS fact_total_amount,
    COALESCE(ds.revenue, 0) - fp.plan_total_amount AS delta_amount,
    COALESCE(ds.revenue, 0) / NULLIF(fp.plan_total_amount, 0) * 100 AS plan_completion_pct
FROM dwh.fact_plan fp
JOIN dwh.dim_date dd
    ON fp.date_id = dd.date_id
LEFT JOIN mart.daily_sales ds
    ON dd.date_value = ds.accounting_date;


-- =========================================================
-- MART: SALES BY ORDER TYPE
-- =========================================================

CREATE OR REPLACE VIEW mart.sales_by_order_type AS
WITH check_channel_level AS (
    SELECT
        dd.date_value AS accounting_date,
        dot.order_channel,
        fs.check_number,
        SUM(fs.amount_discounted) AS check_revenue,
        MAX(fs.guest_count) AS check_guests
    FROM dwh.fact_sales fs
    JOIN dwh.dim_date dd
        ON fs.date_id = dd.date_id
    JOIN dwh.dim_order_type dot
        ON fs.order_type_id = dot.order_type_id
    GROUP BY
        dd.date_value,
        dot.order_channel,
        fs.check_number
)
SELECT
    accounting_date,
    order_channel,
    SUM(check_revenue) AS revenue,
    COUNT(*) AS checks_count,
    SUM(check_guests) AS guests_count
FROM check_channel_level
GROUP BY
    accounting_date,
    order_channel;