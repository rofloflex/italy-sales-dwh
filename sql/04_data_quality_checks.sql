-- =========================================================
-- BASIC DATA QUALITY CHECKS
-- =========================================================

TRUNCATE TABLE stg.data_quality_issues RESTART IDENTITY;

-- Sales: required accounting day
INSERT INTO stg.data_quality_issues (
    source_table,
    source_sheet,
    issue_type,
    issue_description,
    source_key,
    raw_payload
)
SELECT
    'stg.sales_raw',
    source_sheet,
    'missing_accounting_day',
    'Accounting day is empty in sales fact row',
    check_number_raw,
    jsonb_build_object(
        'accounting_day_raw', accounting_day_raw,
        'check_number_raw', check_number_raw,
        'menu_item_raw', menu_item_raw,
        'amount_discounted_raw', amount_discounted_raw
    )
FROM stg.sales_raw
WHERE NULLIF(TRIM(accounting_day_raw), '') IS NULL;

-- Sales: invalid check number format
INSERT INTO stg.data_quality_issues (
    source_table,
    source_sheet,
    issue_type,
    issue_description,
    source_key,
    raw_payload
)
SELECT
    'stg.sales_raw',
    source_sheet,
    'invalid_check_number',
    'Check number is not numeric',
    check_number_raw,
    jsonb_build_object(
        'accounting_day_raw', accounting_day_raw,
        'check_number_raw', check_number_raw,
        'menu_item_raw', menu_item_raw
    )
FROM stg.sales_raw
WHERE NULLIF(TRIM(check_number_raw), '') IS NOT NULL
  AND TRIM(check_number_raw) !~ '^[-]?[0-9]+$';

-- Sales: invalid amount format
INSERT INTO stg.data_quality_issues (
    source_table,
    source_sheet,
    issue_type,
    issue_description,
    source_key,
    raw_payload
)
SELECT
    'stg.sales_raw',
    source_sheet,
    'invalid_amount',
    'Discounted amount is not numeric',
    check_number_raw,
    jsonb_build_object(
        'accounting_day_raw', accounting_day_raw,
        'check_number_raw', check_number_raw,
        'amount_discounted_raw', amount_discounted_raw
    )
FROM stg.sales_raw
WHERE NULLIF(TRIM(amount_discounted_raw), '') IS NOT NULL
  AND TRIM(amount_discounted_raw) !~ '^[-]?[0-9]+([.][0-9]+)?$';

-- Sales: negative amount is kept, but explicitly logged for business review
INSERT INTO stg.data_quality_issues (
    source_table,
    source_sheet,
    issue_type,
    issue_description,
    source_key,
    raw_payload
)
SELECT
    'stg.sales_raw',
    source_sheet,
    'negative_amount',
    'Negative amount found. Row is kept as possible correction/rounding operation',
    check_number_raw,
    jsonb_build_object(
        'accounting_day_raw', accounting_day_raw,
        'check_number_raw', check_number_raw,
        'menu_item_raw', menu_item_raw,
        'amount_discounted_raw', amount_discounted_raw
    )
FROM stg.sales_raw
WHERE TRIM(amount_discounted_raw) ~ '^[-]?[0-9]+([.][0-9]+)?$'
  AND amount_discounted_raw::numeric < 0;

-- Plan: required accounting day
INSERT INTO stg.data_quality_issues (
    source_table,
    source_sheet,
    issue_type,
    issue_description,
    source_key,
    raw_payload
)
SELECT
    'stg.plan_raw',
    source_sheet,
    'missing_accounting_day',
    'Accounting day is empty in plan row',
    accounting_day_raw,
    jsonb_build_object(
        'accounting_day_raw', accounting_day_raw,
        'plan_total_raw', plan_total_raw
    )
FROM stg.plan_raw
WHERE NULLIF(TRIM(accounting_day_raw), '') IS NULL;

-- Plan: invalid total plan format
INSERT INTO stg.data_quality_issues (
    source_table,
    source_sheet,
    issue_type,
    issue_description,
    source_key,
    raw_payload
)
SELECT
    'stg.plan_raw',
    source_sheet,
    'invalid_plan_total',
    'Plan total amount is not numeric',
    accounting_day_raw,
    jsonb_build_object(
        'accounting_day_raw', accounting_day_raw,
        'plan_total_raw', plan_total_raw
    )
FROM stg.plan_raw
WHERE NULLIF(TRIM(plan_total_raw), '') IS NOT NULL
  AND TRIM(plan_total_raw) !~ '^[-]?[0-9]+([.][0-9]+)?$';
