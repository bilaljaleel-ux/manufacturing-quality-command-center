# Manufacturing Quality & Supply Chain Command Center

A SQL + Power BI analytics project simulating a Tier-1 automotive supplier plant, combining Statistical Process Control (SPC) methodology with supply chain performance analysis to identify the root causes of quality and delivery issues.

**Tools used:** PostgreSQL, SQL (CTEs, window functions, joins), Python (data generation), Power BI (data modeling, DAX)

---

## Business Problem

A mid-size Tier-1 automotive supplier is experiencing inconsistent product quality and unreliable supplier deliveries, but leadership has no unified way to see *where* the problems originate — across shifts, machines, suppliers, or specific defect types. This project builds a relational database and interactive dashboard to answer:

1. What is our overall defect rate, and is it improving or worsening?
2. Which defect types cause the most problems, and where should we focus first?
3. Is our manufacturing process statistically capable of meeting tolerance requirements?
4. Which suppliers are reliable, and which are creating downstream risk?

## Data

This project uses a **synthetic dataset** (~200,000 production records + 3,000 supplier delivery records over a 12-month period), generated in Python and grounded in real automotive QC parameters — realistic dimensional tolerances, defect taxonomies, and shift/supplier performance patterns based on my background in Tier-1 automotive manufacturing (robotic welding and CNC wireform operations under Toyota/Honda quality standards).

Synthetic data was used deliberately rather than a public dataset: no publicly available dataset combines relational production, supplier, and shift-level data with raw dimensional measurements suitable for genuine SPC analysis — public datasets in this space are either anonymized sensor data (unusable for business storytelling) or pre-aggregated flat files (unable to support proper relational modeling). Building the dataset from parameters I understand from direct manufacturing experience allowed the analysis to reflect realistic, defensible process behavior.

## Approach

**1. Data modeling** — Designed a star schema (1 fact table for production events, 1 fact table for supplier deliveries, 5 dimension tables) in PostgreSQL, rather than working from a single flat file, to reflect how real BI systems and data warehouses are structured.

**2. SQL analysis** — Wrote analytical SQL using CTEs, window functions, and joins to calculate defect rates, Pareto distributions, and Statistical Process Control metrics (Cp/Cpk) — including catching and correcting a real analytical pitfall (see below).

**3. Dashboard build** — Connected Power BI to PostgreSQL, built a relational data model, and developed 15+ DAX measures to power four report pages.

## Key Findings

**1. Night shift has 3x the defect rate of day shifts.**
Night shift defect rate: ~11.6% vs. ~4.2% for Morning/Afternoon shifts.

**2. The process is not currently capable of reliably meeting spec — and this isn't uniform.**
Initial pooled Cp/Cpk calculations returned misleadingly poor results (~0.83) because they blended fundamentally different operating conditions. Stratifying by shift revealed the real picture: day shifts run close to acceptable capability (Cpk ≈ 1.0), while night shift alone drives the overall number down (Cpk ≈ 0.64) — a distinct, addressable root cause rather than a plant-wide problem. *(Catching and correcting this pooling error mirrors a real methodological pitfall quality engineers are trained to avoid — see Methodology Notes below.)*

**3. Dimensional defects are the leading quality issue.**
Dimensional defects account for 46% of all defects — nearly double the next-highest category (Material, 21%). The top 3 categories account for ~86% of total defect volume.

**4. Supplier tier is a strong, near-perfect predictor of delivery reliability.**
All 4 Tier 2 suppliers deliver on-time less than 50% of the time (46-50%), while all 4 Tier 1 suppliers exceed 82% on-time — a gap with zero overlap between tiers. Material defect rates follow the same pattern, though less sharply.

## Recommendations

- Investigate night-shift-specific process controls (staffing, fatigue management, machine calibration checks) — this is the single highest-leverage fix identified
- Prioritize dimensional tolerance control and incoming material inspection, which together address the majority of defect volume
- Formally evaluate Tier 2 supplier consolidation or a structured supplier improvement program, given the consistent, tier-wide performance gap

## Methodology Notes (Analytical Judgment)

- **Pooled vs. stratified Cp/Cpk**: initial process capability calculations combined all shifts, machines, and suppliers into one statistic, which understated the true capability of well-controlled conditions (day shifts) while masking the specific driver (night shift). This is a well-known SPC pitfall — Cp/Cpk should never be calculated across multiple distinct process states. Correcting this produced a more precise, actionable finding.
- **Truncated chart axes**: default auto-scaled axes in Power BI can visually exaggerate minor trends; axes were manually set to start at zero where appropriate for an honest visual representation.
- **Control limits vs. spec limits**: this project distinguishes between statistical control limits (UCL/LCL, derived from actual process variation) and customer specification limits (USL/LSL, the tolerance requirement) — a distinction that reveals *why* defects occur, not just that they do.

## Project Structure

```
├── generate_data.py              # Python script generating the synthetic dataset
├── sql/
│   ├── 01_create_tables.sql      # Star schema DDL
│   ├── 02_defect_rate_analysis.sql
│   ├── 03_pareto_analysis.sql
│   ├── 04_cpk_analysis.sql
│   └── 05_supplier_scorecard.sql
├── data/                         # Generated CSV files
├── manufacturing_qc_dashboard.pbix
└── README.md
```

## Dashboard Preview
<img width="2767" height="1600" alt="00_cover" src="https://github.com/user-attachments/assets/a132e8d7-43cd-415b-81bb-c4f3aac6dfb7" />
<img width="2767" height="1600" alt="01_executive_overview" src="https://github.com/user-attachments/assets/e2c32d0f-c9eb-445d-b9b6-a274188549fd" />
<img width="2767" height="1600" alt="02_quality_deep_dive" src="https://github.com/user-attachments/assets/2e4d84b4-791f-4db5-a5b8-04f4c70ebead" />
<img width="2767" height="1600" alt="03_process_stability_spc" src="https://github.com/user-attachments/assets/48647640-a5f9-4c7a-91f6-21335f8831c7" />
<img width="2767" height="1600" alt="04_supplier_scorecard" src="https://github.com/user-attachments/assets/62ebc0fa-fcf7-4bb5-bbbb-8b6949682942" />



---

**Author:** Bilal Jaleel
**Background:** Data Analyst with hands-on manufacturing quality control experience (Tier-1 automotive supplier, Toyota/Honda quality standards) combined with a formal analytics background (Post-Graduate Diploma in Predictive Analytics)
