from plotly.graph_objects import Figure as PlotlyFigure
from matplotlib.figure import Figure as MplFigure

from src.continents import CONTINENTS, aggregate_by_continent
from src.visualization import (
    load_data, get_latest_year, figure_to_base64,
    create_hdi_trend, create_top10_chart, create_bottom10_chart,
    create_continent_hdi_bar, create_continent_hdi_spread,
    create_life_expectancy_scatter, create_gni_scatter,
    create_mean_schooling_scatter, create_expected_schooling_scatter,
    create_hdi_distribution, create_continent_hdi_distribution,
    create_correlation_heatmap,
)

df = load_data()
year = get_latest_year(df)
two = ["India", "China"] if {"India", "China"} <= set(df["country"]) else list(df["country"].unique()[:2])

plotly_charts = {
    "1 HDI trend": create_hdi_trend(df),
    "2 Top 10": create_top10_chart(df, year),
    "3 Bottom 10": create_bottom10_chart(df, year),
    "4 Life expectancy": create_life_expectancy_scatter(df, year),
    "5 GNI": create_gni_scatter(df, year),
    "6 Mean schooling": create_mean_schooling_scatter(df, year),
    "7 Expected schooling": create_expected_schooling_scatter(df, year),
}
for name, fig in plotly_charts.items():
    assert isinstance(fig, PlotlyFigure), name
    print("OK Plotly  :", name)

for name, fig in {
    "8 Distribution": create_hdi_distribution(df, year),
    "9 Heatmap": create_correlation_heatmap(df, year),
}.items():
    assert isinstance(fig, MplFigure), name
    assert figure_to_base64(fig).startswith("data:image/png;base64,"), name
    print("OK Seaborn :", name)

# Filter checks
sc = create_life_expectancy_scatter(df, year, countries=two)
assert len(sc.data[0].x) == 2
print("Scatter points with 2 countries:", len(sc.data[0].x), "(expected 2)")

assert len(create_top10_chart(df, 1990).data[0].y) == 10
print("Top 10 rows for 1990:", len(create_top10_chart(df, 1990).data[0].y), "(expected 10)")

assert isinstance(create_top10_chart(df, 1800), PlotlyFigure)
print("Empty-year chart handled:", isinstance(create_top10_chart(df, 1800), PlotlyFigure))

# Trend with selected countries: one line + milestone bar per country + 1 average line
trend = create_hdi_trend(df, countries=two, year=year)
trend_lines = [t.name for t in trend.data if t.type == "scatter"]
trend_bars = [t for t in trend.data if t.type == "bar"]
assert len(trend_lines) == len(two) + 1, trend_lines
assert len(trend_bars) == len(two)
assert "All-country average" in trend_lines
print("Trend lines with 2 countries:", len(trend_lines), "+ milestone bars:", len(trend_bars))

# Trend without countries has 1 full-period average line + 1 milestone bar trace
plain = create_hdi_trend(df)
assert len([t for t in plain.data if t.type == "scatter"]) == 1
assert len([t for t in plain.data if t.type == "bar"]) == 1
print("Global trend traces:", len(plain.data), "(1 line + 1 milestone bar)")

# Continent mapping & aggregation checks
assert df["continent"].isna().sum() == 0, "All 195 countries must map to a continent"
assert set(df["continent"].unique()) == set(CONTINENTS)
cont_latest = aggregate_by_continent(df[df["year"] == year])
assert len(cont_latest) == len(CONTINENTS)
assert cont_latest["country_count"].sum() == df[df["year"] == year]["country"].nunique()
print("All 195 countries mapped across", len(CONTINENTS), "continents")

# Continental chart checks
sample_continents = ["Africa", "Asia", "Europe"]
cont_trend = create_hdi_trend(df, continents=sample_continents, year=year)
cont_names = [t.name for t in cont_trend.data if t.type == "scatter"]
cont_bars = [t for t in cont_trend.data if t.type == "bar"]
assert len(cont_names) == len(sample_continents) + 1, cont_names
assert len(cont_bars) == len(sample_continents)
assert "All-country average" in cont_names
print("Continental trend lines:", len(cont_names), "+ milestone bars:", len(cont_bars))

bar_fig = create_continent_hdi_bar(df, year, sample_continents)
assert isinstance(bar_fig, PlotlyFigure)
assert list(bar_fig.layout.yaxis.categoryarray) == ["Africa", "Asia", "Europe"]

spread_fig = create_continent_hdi_spread(df, year, sample_continents)
assert isinstance(spread_fig, PlotlyFigure)
assert list(spread_fig.layout.yaxis.categoryarray) == ["Africa", "Asia", "Europe"]

cont_sc = create_life_expectancy_scatter(df, year, continents=sample_continents)
assert len(cont_sc.data) == len(sample_continents)

cont_dist_multi = create_continent_hdi_distribution(df, year, sample_continents)
assert isinstance(cont_dist_multi, MplFigure)
assert figure_to_base64(cont_dist_multi).startswith("data:image/png;base64,")

cont_dist_single = create_continent_hdi_distribution(df, year, ["Asia"])
assert isinstance(cont_dist_single, MplFigure)
assert figure_to_base64(cont_dist_single).startswith("data:image/png;base64,")

cont_hm = create_correlation_heatmap(df, year, continents=sample_continents)
assert isinstance(cont_hm, MplFigure)
assert figure_to_base64(cont_hm).startswith("data:image/png;base64,")

# Country-filtered correlation heatmap & distribution:
# < 3 countries falls back to all-country correlation; 3+ countries scopes both.
from src.visualization import get_correlation_matrix

assert get_correlation_matrix(df, year, countries=["India"]).equals(
    get_correlation_matrix(df, year)
)
one_country_hm = create_correlation_heatmap(df, year, countries=["India"])
assert isinstance(one_country_hm, MplFigure)
assert figure_to_base64(one_country_hm).startswith("data:image/png;base64,")

three_country_hm = create_correlation_heatmap(
    df, year, countries=["Bangladesh", "India", "Pakistan"]
)
assert isinstance(three_country_hm, MplFigure)
assert figure_to_base64(three_country_hm).startswith("data:image/png;base64,")

three_country_dist = create_hdi_distribution(
    df, year, countries=["Bangladesh", "India", "Pakistan"]
)
assert isinstance(three_country_dist, MplFigure)
assert figure_to_base64(three_country_dist).startswith("data:image/png;base64,")
print("OK Continental & Country-scoped correlation/distribution charts (Plotly + Seaborn)")

# Data check
row = df.loc[df["Life_Expectancy"].idxmin(), ["country", "year", "Life_Expectancy"]]
print("\nLowest life expectancy row:\n", row.to_string())
print("\nALL CHART TESTS PASSED")