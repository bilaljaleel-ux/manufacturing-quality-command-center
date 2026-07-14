-- ============================================================
-- Supplier Scorecard: On-Time Delivery + Material Defect Correlation
-- ============================================================

WITH delivery_performance AS (
    SELECT 
        supplier_id,
        COUNT(*) AS total_deliveries,
        SUM(CASE WHEN actual_delivery_date <= expected_delivery_date THEN 1 ELSE 0 END) AS on_time_deliveries,
        ROUND(
            100.0 * SUM(CASE WHEN actual_delivery_date <= expected_delivery_date THEN 1 ELSE 0 END) / COUNT(*), 
            2
        ) AS on_time_pct,
        ROUND(AVG(actual_delivery_date - expected_delivery_date), 2) AS avg_delay_days
    FROM fact_supplier_deliveries
    GROUP BY supplier_id
),
material_defect_performance AS (
    SELECT 
        supplier_id,
        COUNT(*) AS total_units,
        SUM(CASE WHEN defect_type_id = 4 THEN 1 ELSE 0 END) AS material_defects,
        ROUND(
            100.0 * SUM(CASE WHEN defect_type_id = 4 THEN 1 ELSE 0 END) / COUNT(*), 
            2
        ) AS material_defect_pct
    FROM fact_production
    GROUP BY supplier_id
)
SELECT 
    ds.supplier_name,
    ds.region,
    ds.supplier_tier,
    dp.total_deliveries,
    dp.on_time_pct,
    dp.avg_delay_days,
    mdp.material_defect_pct
FROM dim_supplier ds
JOIN delivery_performance dp ON ds.supplier_id = dp.supplier_id
JOIN material_defect_performance mdp ON ds.supplier_id = mdp.supplier_id
ORDER BY dp.on_time_pct ASC;
