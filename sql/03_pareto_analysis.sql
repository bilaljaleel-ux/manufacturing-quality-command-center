-- ============================================================
-- Pareto Analysis: Defect Type Distribution
-- Uses a CTE + window function to calculate cumulative %
-- ============================================================

WITH defect_summary AS (
    SELECT 
        dt.defect_type_name,
        COUNT(*) AS defect_count,
        ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_total
    FROM fact_production fp
    JOIN dim_defect_type dt ON fp.defect_type_id = dt.defect_type_id
    WHERE fp.defect_type_id != 5
    GROUP BY dt.defect_type_name
)
SELECT 
    defect_type_name,
    defect_count,
    pct_of_total,
    ROUND(SUM(pct_of_total) OVER (ORDER BY defect_count DESC), 2) AS cumulative_pct
FROM defect_summary
ORDER BY defect_count DESC;
