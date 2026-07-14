-- ============================================================
-- Statistical Process Control: Cp/Cpk Analysis
-- ============================================================

-- Version 1: Pooled Cpk by part (methodological pitfall - see README)
-- This blends multiple shifts/machines/suppliers together, which
-- understates capability. Kept here to document the analytical
-- correction made in Version 2.
WITH part_stats AS (
    SELECT 
        dp.part_name,
        (dp.target_dimension_mm + dp.tolerance_mm) AS usl,
        (dp.target_dimension_mm - dp.tolerance_mm) AS lsl,
        AVG(fp.measured_dimension_mm) AS process_mean,
        STDDEV_SAMP(fp.measured_dimension_mm) AS process_stddev
    FROM fact_production fp
    JOIN dim_part dp ON fp.part_id = dp.part_id
    GROUP BY dp.part_name, dp.target_dimension_mm, dp.tolerance_mm
)
SELECT 
    part_name,
    ROUND(process_stddev, 4) AS process_stddev,
    ROUND((usl - lsl) / (6 * process_stddev), 3) AS cp,
    ROUND(
        LEAST(
            (usl - process_mean) / (3 * process_stddev),
            (process_mean - lsl) / (3 * process_stddev)
        ), 3
    ) AS cpk
FROM part_stats
ORDER BY cpk ASC;

-- Version 2: Cpk stratified by shift (the corrected, actionable version)
-- Reveals that night shift alone drives poor capability, not the
-- plant as a whole.
WITH shift_part_stats AS (
    SELECT 
        ds.shift_name,
        dp.part_name,
        (dp.target_dimension_mm + dp.tolerance_mm) AS usl,
        (dp.target_dimension_mm - dp.tolerance_mm) AS lsl,
        AVG(fp.measured_dimension_mm) AS process_mean,
        STDDEV_SAMP(fp.measured_dimension_mm) AS process_stddev
    FROM fact_production fp
    JOIN dim_part dp ON fp.part_id = dp.part_id
    JOIN dim_shift ds ON fp.shift_id = ds.shift_id
    GROUP BY ds.shift_name, dp.part_name, dp.target_dimension_mm, dp.tolerance_mm
)
SELECT 
    shift_name,
    part_name,
    ROUND(process_stddev, 4) AS process_stddev,
    ROUND(
        LEAST(
            (usl - process_mean) / (3 * process_stddev),
            (process_mean - lsl) / (3 * process_stddev)
        ), 3
    ) AS cpk
FROM shift_part_stats
ORDER BY part_name, cpk ASC;
