-- Customer Master Data Quality Analytics
-- SQL validation checks for analyst reporting and MDM workflows.

-- 1. Completeness checks
SELECT
    COUNT(*) AS total_records,
    SUM(CASE WHEN email IS NULL OR email = '' THEN 1 ELSE 0 END) AS missing_email_records,
    SUM(CASE WHEN phone IS NULL OR phone = '' THEN 1 ELSE 0 END) AS missing_phone_records,
    SUM(CASE WHEN city IS NULL OR city = '' THEN 1 ELSE 0 END) AS missing_city_records
FROM raw_customers;

-- 2. Duplicate detection by email
SELECT
    LOWER(TRIM(email)) AS email_key,
    COUNT(*) AS duplicate_count
FROM raw_customers
WHERE email IS NOT NULL AND email <> ''
GROUP BY LOWER(TRIM(email))
HAVING COUNT(*) > 1;

-- 3. Duplicate detection by normalized phone
SELECT
    phone,
    COUNT(*) AS duplicate_count
FROM raw_customers
WHERE phone IS NOT NULL AND phone <> ''
GROUP BY phone
HAVING COUNT(*) > 1;

-- 4. KYC exception report
SELECT
    source_system,
    kyc_status,
    COUNT(*) AS record_count
FROM raw_customers
WHERE kyc_status <> 'Verified'
GROUP BY source_system, kyc_status
ORDER BY record_count DESC;

-- 5. Segment-level reporting view
SELECT
    segment,
    COUNT(DISTINCT golden_customer_id) AS golden_customers,
    SUM(total_revenue) AS total_revenue,
    AVG(customer_quality_score) AS avg_quality_score,
    SUM(open_tickets) AS open_tickets
FROM customer_360_reporting_view
GROUP BY segment
ORDER BY total_revenue DESC;
