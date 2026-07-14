-- ============================================================
-- Manufacturing QC Database Schema
-- Star schema: 1 fact table + 5 dimension tables
-- ============================================================

-- Dimension: Shift
CREATE TABLE dim_shift (
    shift_id INTEGER PRIMARY KEY,
    shift_name VARCHAR(50) NOT NULL
);

-- Dimension: Machine
CREATE TABLE dim_machine (
    machine_id INTEGER PRIMARY KEY,
    machine_name VARCHAR(50) NOT NULL,
    machine_type VARCHAR(50) NOT NULL,
    install_date DATE NOT NULL
);

-- Dimension: Supplier
CREATE TABLE dim_supplier (
    supplier_id INTEGER PRIMARY KEY,
    supplier_name VARCHAR(100) NOT NULL,
    region VARCHAR(50) NOT NULL,
    supplier_tier VARCHAR(10) NOT NULL
);

-- Dimension: Part
CREATE TABLE dim_part (
    part_id INTEGER PRIMARY KEY,
    part_name VARCHAR(100) NOT NULL,
    part_category VARCHAR(50) NOT NULL,
    target_dimension_mm NUMERIC(8,4) NOT NULL,
    tolerance_mm NUMERIC(8,4) NOT NULL
);

-- Dimension: Defect Type
CREATE TABLE dim_defect_type (
    defect_type_id INTEGER PRIMARY KEY,
    defect_type_name VARCHAR(50) NOT NULL,
    defect_category VARCHAR(20) NOT NULL
);

-- Fact table: Production
-- Each row = one manufactured unit
-- Foreign keys link to every dimension table above
CREATE TABLE fact_production (
    production_id INTEGER PRIMARY KEY,
    production_timestamp TIMESTAMP NOT NULL,
    shift_id INTEGER REFERENCES dim_shift(shift_id),
    machine_id INTEGER REFERENCES dim_machine(machine_id),
    supplier_id INTEGER REFERENCES dim_supplier(supplier_id),
    part_id INTEGER REFERENCES dim_part(part_id),
    measured_dimension_mm NUMERIC(10,4) NOT NULL,
    defect_type_id INTEGER REFERENCES dim_defect_type(defect_type_id)
);

-- Indexes on foreign keys speed up the JOIN-heavy analytical queries
-- we'll be running (Power BI will thank us for these too)
CREATE INDEX idx_fact_shift ON fact_production(shift_id);
CREATE INDEX idx_fact_machine ON fact_production(machine_id);
CREATE INDEX idx_fact_supplier ON fact_production(supplier_id);
CREATE INDEX idx_fact_part ON fact_production(part_id);
CREATE INDEX idx_fact_defect ON fact_production(defect_type_id);
CREATE INDEX idx_fact_timestamp ON fact_production(production_timestamp);
