# Project Context — DV-HDI-INDEX

## 1. Overview
**Title:** Analysis of Human Development Index and Visualization (`DV-HDI-INDEX`)  
**Course:** Data Visualization Lab (`BISL504`), Dept. of Information Science & Engineering, The National Institute of Engineering (NIE), Mysuru  
**Academic Year:** 2026–27  
**Team Members:**
- Muhammad Laraib Jamal (`4NI24IS109`)
- Nadeem Siddique (`4NI24IS113`)
- Manan Maheshwari (`4NI24IS099`)
- N Ravi Kiran (`4NI24IS112`)

**Guides:** Dr. K. Raghuveer (Professor, Dept. of ISE) & Ms. Sandhya N (Assistant Professor, Dept. of ISE)

---

## 2. Problem Statement & Objective
The United Nations Development Programme (UNDP) publishes Human Development Index (HDI) data as large spreadsheets (`data/raw/hdr-data (3).xlsx`) in long/wide formats with missing country-year values and no built-in interactive exploration or continental rollup.

The objective of this project is to clean and structure the UNDP dataset into an interactive Python + Dash web dashboard (`http://127.0.0.1:8050`) that enables users to:
1. Explore global HDI rankings and long-term trends (`1990–2023`) across **195** countries.
2. Compare individual countries' HDI trajectories, indicator profiles, and (for 3+ countries) scoped distributions/correlations against the all-country average, including one-click continent shortcuts (`All in <Continent>`) inside the country filter.
3. Compare six UNSD M49 continents (`Africa`, `Asia`, `Europe`, `North America`, `Oceania`, `South America`) by aggregating country-level data into continental averages and spreads.
4. Examine relationships between HDI and its four core indicators: `Life_Expectancy`, `Mean_Years_Schooling`, `Expected_Years_Schooling`, and `GNI_Per_Capita`.

---

## 3. Dataset Context
- **Raw Source:** `data/raw/hdr-data (3).xlsx` (UNDP Human Development Report)
- **Processed Dataset:** `data/processed/HDI_cleaned.csv` (and `.xlsx`)
- **Dimensions:** `6,630` rows = `195` countries × `34` years (`1990–2023`), `0` duplicate country-year rows, `0` missing values in core columns (`HDI_Rank` is mostly empty and unused).
- **Columns:** `countryIsoCode`, `country`, `year`, `HDI`, `Life_Expectancy`, `Mean_Years_Schooling`, `Expected_Years_Schooling`, `GNI_Per_Capita`, `HDI_Rank`, plus derived `continent` attached at load time via `src/continents.py`.
- **Known Data Notes:**
  - Missing values in the raw export were filled during preprocessing (`src/preprocessin.py`) using per-country linear interpolation and an indicator median fallback; filled values are not flagged in `HDI_cleaned.csv`.
  - Historical anomalies such as Rwanda's `1994` life expectancy (`12.158` years) are genuine and preserved unchanged.
  - Population weights are not present in `HDI_cleaned.csv`, so global and continental aggregates are unweighted arithmetic means across countries.

---

## 4. Repository Structure
```text
DV-HDI-INDEX/
├── data/
│   ├── raw/hdr-data (3).xlsx
│   └── processed/HDI_cleaned.csv, HDI_cleaned.xlsx
├── src/
│   ├── preprocessin.py         # Data cleaning, validation, pivoting, interpolation
│   ├── continents.py           # 195-country UN M49 ISO-3 -> continent map & aggregation
│   └── visualization.py        # All Plotly & Seaborn/Matplotlib chart functions
├── dashboard/
│   ├── app.py                  # Dash layout, callbacks, and KPI logic
│   └── assets/style.css        # Responsive styling, sticky filter bar, focus rings
├── tests/
│   └── test_charts.py          # Automated chart, filter, and continent checks
├── docs/
│   ├── AI_critique_log.md
│   ├── HDI_Project_Summary.pdf
│   ├── HDI_Project_Presentation.pptx
│   └── HDI_Analysis_and_Visualization_Report.docx
├── context.md
├── design.md
├── decision.md
├── README.md
└── requirements.txt
```
