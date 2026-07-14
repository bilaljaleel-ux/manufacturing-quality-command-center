-- ============================================================
-- Defect Rate Analysis
-- ============================================================

-- Overall defect rate baseline
SELECT 
    COUNT(*) AS total_units,
    SUM(CASE WHEN defect_type_id != 5 THEN 1 ELSE 0 END) AS defective_units,
    ROUND(
        100.0 * SUM(CASE WHEN defect_type_id != 5 THEN 1 ELSE 0 END) / COUNT(*), 
        2
    ) AS defect_rate_pct
FROM fact_production;

-- Defect rate by shift
SELECT 
    ds.shift_name,
    COUNT(*) AS total_units,
    SUM(CASE WHEN fp.defect_type_id != 5 THEN 1 ELSE 0 END) AS defective_units,
    ROUND(
        100.0 * SUM(CASE WHEN fp.defect_type_id != 5 THEN 1 ELSE 0 END) / COUNT(*), 
        2
    ) AS defect_rate_pct
FROM fact_production fp
JOIN dim_shift ds ON fp.shift_id = ds.shift_id
GROUP BY ds.shift_name
ORDER BY defect_rate_pct DESC;
