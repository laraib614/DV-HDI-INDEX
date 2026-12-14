# Engineering & Design Decisions Log — DV-HDI-INDEX

## 1. Data & Continental Modeling Decisions
- **Keep `HDI_cleaned.csv` schema unchanged; attach `continent` dynamically (`src/continents.py`):**
  - *Decision:* Map `countryIsoCode` to continents at load time via `add_continent_column()` rather than rewriting `data/processed/HDI_cleaned.csv`.
  - *Reason:* Preserves backward compatibility with existing scripts/reports while cleanly supporting all `195` countries (Plotly's built-in `gapminder` dataset covered only `138` of `195` ISO codes).
- **UNSD M49 6-continent taxonomy:**
  - *Decision:* Use `Africa`, `Asia`, `Europe`, `North America`, `Oceania`, and `South America` (`RUS` -> `Europe`; `ARM`, `AZE`, `CYP`, `GEO`, `KAZ`, `TUR` -> `Asia`; Central America & Caribbean -> `North America`).
  - *Reason:* Standard, mutually exclusive statistical mapping with `0` unmapped countries.
- **Unweighted country mean for continental aggregation:**
  - *Decision:* Combine countries in each continent using the arithmetic mean of `HDI` and its four indicators.
  - *Reason:* `HDI_cleaned.csv` contains no population column; unweighted country means match the dashboard's existing `All-country average` (`df.groupby("year")["HDI"].mean()`).
- **Preserve Rwanda 1994 anomaly (`12.158` years):**
  - *Decision:* Keep extreme but historically real values untouched during preprocessing.

---

## 2. Dashboard Interaction & Callback Decisions
- **Mutually exclusive `Continents to compare` and `Countries to compare` filters:**
  - *Decision:* Enforce single-mode comparison (`sync_exclusive_filters` clears the opposite dropdown; `update_dashboard` drops `continents` if both ever arrive together).
  - *Reason:* Mixing continental averages and individual countries on the same trend, scatter, and KPI cards created visual clutter and apples-to-oranges comparisons.
- **Explicit Apply & Reset buttons instead of live-on-change updates:**
  - *Decision:* Require clicking **Apply** to recompute charts, with an amber hint (`show_pending_hint`) when staged filters differ from `applied-filters`.
  - *Reason:* Avoids regenerating Matplotlib/Seaborn PNGs on every keystroke or multi-select click.
- **Rebuild `rankings-wrap` dynamically instead of CSS-hiding Plotly charts:**
  - *Decision:* Return `None` (Country mode), `rankings_section(...)` (Global mode), or `continental_section(...)` (Continental mode) from `update_dashboard`, and force `.graph { height: 400px !important; }` in `style.css`.
  - *Reason:* Plotly cannot measure container width/height inside a `display: none` element, which previously caused charts to return at `0 px` height after Reset.

---

## 3. Chart & Visual Encoding Decisions
- **Continent shortcuts inside `Countries to compare` (`__continent__:<name>`):**
  - *Decision:* Place six `All in <Continent>` shortcuts at the top of `country-dropdown`. Selecting one locks (`disabled: True`) all other options until unchecked or reset, and expands to that continent's countries on Apply using the normal Country comparison charts (while `Select All` strips the shortcuts and selects the 195 countries).
  - *Reason:* Lets users compare every country inside a continent in one click without mixing continental-average mode and country mode.
- **Hide Distribution & fall back to global Correlation only when `< 3` countries are selected:**
  - *Decision:* When `1–2` countries are selected, hide the HDI Distribution, update the section heading to `"Correlation"`, and fall back to the 195-country correlation for `year`. When `3+` countries are selected, show both `create_hdi_distribution` and `create_correlation_heatmap` scoped to the selected countries.
  - *Reason:* A histogram or correlation matrix on 1–2 rows is statistically uninformative, whereas `3+` countries (such as `Bangladesh, India, Pakistan` or `All in Asia`) supports meaningful scoped distribution and correlation charts.
- **Use Okabe-Ito palette with fixed `CONTINENT_COLOURS`:**
  - *Decision:* Assign one distinct color-blind-safe hue per continent across Plotly and Seaborn (`showfliers=False` on `sns.boxplot` so `sns.stripplot` dots aren't duplicated).
  - *Reason:* Ensures visual continuity across trend, bar, box, scatter, and distribution charts.
- **Category ordering & annotation placement in continental bar/spread charts:**
  - *Decision:* Set explicit `categoryorder="array"` (lowest HDI at bottom, highest at top) and place the `Global avg` annotation above the plot (`yref="paper", y=1.02`) instead of inside the bars.
  - *Reason:* Prevents `Global avg` text from overlapping the `Europe` bar and aligns bar and box-plot order top-to-bottom.
- **Retain `coolwarm` correlation heatmap palette (`docs/AI_critique_log.md`, CA-7):**
  - *Decision:* Keep `coolwarm` with numeric cell annotations (`fmt=".2f"`) rather than switching to a sequential palette, preserving the original project specification.
