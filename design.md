# System & Visualization Design — DV-HDI-INDEX

## 1. Architecture
The application is structured into four decoupled layers:
1. **Data Layer (`data/processed/HDI_cleaned.csv`):** Static cleaned CSV loaded once at startup by `load_data()` in `src/visualization.py`.
2. **Domain & Aggregation Layer (`src/continents.py`):**
   - `COUNTRY_TO_CONTINENT` maps all `195` `countryIsoCode` values to six continents (`Africa`, `Asia`, `Europe`, `North America`, `Oceania`, `South America`) following UNSD M49 macro-geographical boundaries.
   - `add_continent_column(df)` attaches `continent` dynamically without mutating the CSV on disk.
   - `aggregate_by_continent(df, continents)` computes `country_count` (`nunique`) and unweighted country means for `HDI`, `Life_Expectancy`, `Mean_Years_Schooling`, `Expected_Years_Schooling`, and `GNI_Per_Capita`.
3. **Visualization Engine (`src/visualization.py`):**
   - **Plotly (`create_hdi_trend`, `create_top10_chart`, `create_bottom10_chart`, `create_continent_hdi_bar`, `create_continent_hdi_spread`, indicator scatter plots):** Interactive charts with custom hover templates, zoom/pan, and PNG export.
   - **Seaborn + Matplotlib (`create_hdi_distribution`, `create_continent_hdi_distribution`, `create_correlation_heatmap`):** Rendered server-side to base64 PNG data URIs via `figure_to_base64()` inside `dcc.Loading` wrappers.
4. **Web UI & Callback Layer (`dashboard/app.py`, `dashboard/assets/style.css`):**
   - Dash (Flask) app with a sticky filter bar on wide screens (`>= 901px`), 4-card `.kpi-strip`, and responsive 2-column `.chart-grid` (`1fr` below `900px`).

---

## 2. Three Mutually Exclusive Dashboard Modes
The dashboard operates in strictly one mode at a time (`sync_exclusive_filters` clears the opposite dropdown whenever a continent or country is selected, and `update_dashboard` guards against combined state):

| Mode | Active Filter | KPI Strip | Trend Chart | Rankings / Comparison Section | Indicator Scatters | Distribution & Heatmap |
|---|---|---|---|---|---|---|
| **Global View** | `Year` only | All 195 countries | Single global mean line (`1990–2023`) + year marker | Top 10 & Bottom 10 countries | All 195 countries | Histogram + Correlation heatmap (all 195) |
| **Country Comparison (`< 3` countries)** | `Year` + `1–2 Countries` | Selected countries | 1 line per country + dashed global average | Hidden (`None`) | Selected countries (labelled) | Histogram hidden; title `"Correlation"`; Heatmap centered (all 195) |
| **Country Comparison (`3+` countries / continent shortcut)** | `Year` + `3+ Countries` (or `All in <Continent>`) | Selected countries | 1 line per country + dashed global average | Hidden (`None`) | Selected countries (labelled if `<= 12`) | Histogram + Correlation heatmap scoped to selected countries |
| **Continental Comparison** | `Year` + `Continents` | Selected continents (or highest/lowest country if 1 continent) | 1 line per continent + dashed global average | `Average HDI by Continent` bar + `HDI Spread` box plot | Combined continental averages (labelled) | Seaborn Box+Strip (or Histogram for 1 continent) + scoped Heatmap |

---

## 3. Visual & Accessibility Design Choices
Recorded and evaluated in `docs/AI_critique_log.md`:
- **Data-Ink Ratio:** Unified `.kpi-strip` with hairline dividers, direct value labels (`%{x:.3f}`) on bars, horizontal bottom legends (`y = -0.22`) so plot width is preserved, and semi-transparent scatter markers (`opacity = 0.85`).
- **Color Accessibility:** Color-blind-safe Okabe-Ito `PALETTE` shared across Plotly and Seaborn, with a fixed `CONTINENT_COLOURS` mapping so every continent keeps the same color across all charts. Global averages use a dashed grey line (`#6B7280`), and small scatter selections print text labels directly on points.
- **Layout Hierarchy:** Compact navy header (`#0B2E4F`), plain white chart cards (`#FFFFFF` on `#F2F4F7` paper), and explicit `400px` / `440px` `.graph` CSS heights to prevent Plotly collapse inside `dcc.Loading`.
- **Interactivity Affordances:** Explicit **Apply** and **Reset** buttons prevent regenerating Seaborn PNGs on every dropdown click, paired with a live view status pill, dynamic filter note, and an amber pending-change hint (`show_pending_hint`).
