"""
Manufacturing QC Dataset Generator
------------------------------------
Generates a realistic synthetic dataset simulating a Tier-1 automotive
supplier plant: machining/stamping + assembly, across multiple shifts,
machines, suppliers, and part types.

Output: a set of CSVs, ready to load into PostgreSQL.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta


np.random.seed(42)

# ============================================================
# DIMENSION TABLES
# ============================================================

# ---- dim_shift ----
# Three shifts is standard in automotive manufacturing (24hr operation).
dim_shift = pd.DataFrame({
    "shift_id": [1, 2, 3],
    "shift_name": ["Morning (6AM-2PM)", "Afternoon (2PM-10PM)", "Night (10PM-6AM)"]
})

# ---- dim_machine ----
# 5 machines, each with a type and an install_date
dim_machine = pd.DataFrame({
    "machine_id": [1, 2, 3, 4, 5],
    "machine_name": ["CNC-01", "CNC-02", "STAMP-01", "STAMP-02", "ASSY-01"],
    "machine_type": ["CNC Machining", "CNC Machining", "Stamping", "Stamping", "Assembly"],
    "install_date": pd.to_datetime(["2019-03-01", "2021-07-15", "2018-01-10", "2022-05-20", "2020-11-01"])
})

# ---- dim_supplier ----
# 8 suppliers feeding raw material/components. Different reliability tiers

dim_supplier = pd.DataFrame({
    "supplier_id": range(1, 9),
    "supplier_name": [
        "Al Rashid Metals", "Continental Alloys", "Gulf Precision Components",
        "Sharma Industrial Supply", "Nakamura Steel Co", "Emirates Fasteners",
        "Bosch Component Partners", "Delta Forge Works"
    ],
    "region": ["UAE", "Germany", "UAE", "India", "Japan", "UAE", "Germany", "India"],
    "supplier_tier": ["Tier 1", "Tier 1", "Tier 2", "Tier 2", "Tier 1", "Tier 2", "Tier 1", "Tier 2"]
})

# ---- dim_part ----
# 6 part types with realistic automotive tolerance specs (mm).
# target_dim = nominal spec, tolerance = +/- allowed deviation.
dim_part = pd.DataFrame({
    "part_id": range(1, 7),
    "part_name": [
        "Drive Shaft", "Mounting Bracket", "Housing Cover",
        "Gear Hub", "Suspension Arm", "Bearing Sleeve"
    ],
    "part_category": ["Machined", "Stamped", "Stamped", "Machined", "Stamped", "Machined"],
    "target_dimension_mm": [45.00, 12.50, 8.00, 30.00, 15.00, 22.00],
    "tolerance_mm": [0.05, 0.10, 0.08, 0.04, 0.12, 0.03]
})

# ---- dim_defect_type ----
# Standard automotive QC defect taxonomy: dimensional (measurement out of
# spec), surface (visual/cosmetic), assembly (fit/function), material (raw
# material issue traced to supplier).
dim_defect_type = pd.DataFrame({
    "defect_type_id": range(1, 6),
    "defect_type_name": ["Dimensional", "Surface", "Assembly", "Material", "None"],
    "defect_category": ["Critical", "Minor", "Major", "Critical", "N/A"]
})

# Save dimension tables
dim_shift.to_csv("/home/claude/manufacturing_qc/dim_shift.csv", index=False)
dim_machine.to_csv("/home/claude/manufacturing_qc/dim_machine.csv", index=False)
dim_supplier.to_csv("/home/claude/manufacturing_qc/dim_supplier.csv", index=False)
dim_part.to_csv("/home/claude/manufacturing_qc/dim_part.csv", index=False)
dim_defect_type.to_csv("/home/claude/manufacturing_qc/dim_defect_type.csv", index=False)

print("Dimension tables created:")
print(f"  dim_shift: {len(dim_shift)} rows")
print(f"  dim_machine: {len(dim_machine)} rows")
print(f"  dim_supplier: {len(dim_supplier)} rows")
print(f"  dim_part: {len(dim_part)} rows")
print(f"  dim_defect_type: {len(dim_defect_type)} rows")

# ============================================================
# FACT TABLE: fact_production
# ============================================================
# One row = one unit produced. ~50,000 rows across a 6-month window.

N_RECORDS = 200000
START_DATE = datetime(2024, 7, 1)
END_DATE = datetime(2025, 6, 30)

# Random timestamps spread across the 6-month window
date_range_seconds = int((END_DATE - START_DATE).total_seconds())
random_seconds = np.random.randint(0, date_range_seconds, N_RECORDS)
production_timestamps = [START_DATE + timedelta(seconds=int(s)) for s in random_seconds]
production_timestamps.sort() 

# Assign each unit to a shift based on hour of day
def assign_shift(ts):
    hour = ts.hour
    if 6 <= hour < 14:
        return 1  # Morning
    elif 14 <= hour < 22:
        return 2  # Afternoon
    else:
        return 3  # Night

shift_ids = [assign_shift(ts) for ts in production_timestamps]

# Randomly assign machine, supplier, part per unit
machine_ids = np.random.choice(dim_machine["machine_id"], N_RECORDS)
supplier_ids = np.random.choice(dim_supplier["supplier_id"], N_RECORDS)
part_ids = np.random.choice(dim_part["part_id"], N_RECORDS)

# Build a lookup dict for part specs (target dimension + tolerance)
part_specs = dim_part.set_index("part_id")[["target_dimension_mm", "tolerance_mm"]].to_dict("index")

# Build lookup for machine install dates (to compute machine "age" effect)
machine_install = dim_machine.set_index("machine_id")["install_date"].to_dict()

# Build lookup for supplier tier (Tier 2 = slightly higher defect risk)
supplier_tier = dim_supplier.set_index("supplier_id")["supplier_tier"].to_dict()

measured_dimensions = []
defect_type_ids = []

for i in range(N_RECORDS):
    part_id = part_ids[i]
    target = part_specs[part_id]["target_dimension_mm"]
    tolerance = part_specs[part_id]["tolerance_mm"]

    # Base process variation: a well-controlled process has a standard
    # deviation of roughly tolerance/4 (this gives a baseline Cpk around 1.33,
    # which is the real automotive industry minimum acceptable target)
    base_std = tolerance / 4

    # Risk multipliers - these SLIGHTLY widen the distribution (more variation)
    # under worse conditions, which is what happens in real manufacturing
    risk_multiplier = 1.0
    if shift_ids[i] == 3:  # Night shift
        risk_multiplier *= 1.6
    machine_age_years = (production_timestamps[i] - machine_install[machine_ids[i]]).days / 365
    if machine_age_years > 4:
        risk_multiplier *= 1.3
    if supplier_tier[supplier_ids[i]] == "Tier 2":
        risk_multiplier *= 1.2

    measured = np.random.normal(loc=target, scale=base_std * risk_multiplier)
    measured_dimensions.append(round(measured, 4))

    # Determine defect type based on how far outside tolerance the measurement is
    deviation = abs(measured - target)
    if deviation > tolerance:
        defect_type_ids.append(1)  # Dimensional defect
    else:
        # Small independent chance of surface/assembly/material defects,
        # unrelated to the dimensional measurement - also risk-adjusted.
        # ALSO add a separate, smaller chance of a "soft" dimensional defect
        # here (deviation close to but not over tolerance, still flagged as a
        # dimensional near-miss) so Dimensional becomes the clear dominant
        # defect category overall - realistic for a process where tolerance
        # control is the primary quality driver.
        defect_roll = np.random.random()
        defect_threshold = 0.025 * risk_multiplier  # baseline ~2.5% non-dimensional defect rate

        # Near-miss dimensional defects: measurement within 90-100% of tolerance
        # limit gets flagged as a dimensional defect too (borderline out-of-spec
        # calls, which real QC processes often do flag conservatively)
        near_miss_threshold = tolerance * 0.85
        if deviation > near_miss_threshold and np.random.random() < 0.5:
            defect_type_ids.append(1)  # Dimensional (near-miss, flagged conservatively)
        elif defect_roll < defect_threshold * 0.35:
            defect_type_ids.append(2)  # Surface
        elif defect_roll < defect_threshold * 0.6:
            defect_type_ids.append(3)  # Assembly
        elif defect_roll < defect_threshold:
            defect_type_ids.append(4)  # Material
        else:
            defect_type_ids.append(5)  # None - good part

fact_production = pd.DataFrame({
    "production_id": range(1, N_RECORDS + 1),
    "production_timestamp": production_timestamps,
    "shift_id": shift_ids,
    "machine_id": machine_ids,
    "supplier_id": supplier_ids,
    "part_id": part_ids,
    "measured_dimension_mm": measured_dimensions,
    "defect_type_id": defect_type_ids
})

fact_production.to_csv("/home/claude/manufacturing_qc/fact_production.csv", index=False)

print(f"\nfact_production: {len(fact_production)} rows")
print(f"Defect rate: {(fact_production['defect_type_id'] != 5).mean() * 100:.2f}%")
print(fact_production.head())

# ============================================================
# FACT TABLE: fact_supplier_deliveries
# ============================================================
# One row = one delivery order from a supplier. This lets us calculate
# real on-time delivery performance, separate from production defects.
# Tier 2 suppliers get a higher chance of being late (realistic - less
# mature logistics/planning), and a wider spread of delay severity.

N_DELIVERIES = 3000

delivery_ids = range(1, N_DELIVERIES + 1)
delivery_supplier_ids = np.random.choice(dim_supplier["supplier_id"], N_DELIVERIES)

order_date_seconds = np.random.randint(0, date_range_seconds, N_DELIVERIES)
order_dates = [START_DATE + timedelta(seconds=int(s)) for s in order_date_seconds]

expected_lead_days = np.random.randint(5, 15, N_DELIVERIES)  # typical supplier lead time
expected_delivery_dates = [od + timedelta(days=int(d)) for od, d in zip(order_dates, expected_lead_days)]

actual_delivery_dates = []
quantities = []

for i in range(N_DELIVERIES):
    sup_id = delivery_supplier_ids[i]
    tier = supplier_tier[sup_id]

    # Tier 2 suppliers: higher chance of delay, and delays tend to be longer
    if tier == "Tier 2":
        delay_days = np.random.choice(
            [0, 0, 0, 1, 2, 3, 5, 7, 10],  # more weight on delays, and longer ones
            p=[0.35, 0.1, 0.05, 0.1, 0.1, 0.1, 0.1, 0.05, 0.05]
        )
    else:
        delay_days = np.random.choice(
            [0, 0, 0, 0, 1, 2, 3],  # mostly on-time, small delays only
            p=[0.55, 0.15, 0.1, 0.05, 0.07, 0.05, 0.03]
        )

    actual_delivery_dates.append(expected_delivery_dates[i] + timedelta(days=int(delay_days)))
    quantities.append(np.random.randint(500, 5000))

fact_supplier_deliveries = pd.DataFrame({
    "delivery_id": delivery_ids,
    "supplier_id": delivery_supplier_ids,
    "order_date": order_dates,
    "expected_delivery_date": expected_delivery_dates,
    "actual_delivery_date": actual_delivery_dates,
    "quantity_ordered": quantities
})

fact_supplier_deliveries.to_csv("/home/claude/manufacturing_qc/fact_supplier_deliveries.csv", index=False)

on_time_rate = (fact_supplier_deliveries["actual_delivery_date"] <= fact_supplier_deliveries["expected_delivery_date"]).mean()
print(f"\nfact_supplier_deliveries: {len(fact_supplier_deliveries)} rows")
print(f"Overall on-time delivery rate: {on_time_rate*100:.2f}%")
