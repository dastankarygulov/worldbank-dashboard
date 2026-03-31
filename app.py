"""
World Bank Economic Dashboard
Fetches live data from the World Bank Open Data API and displays
interactive charts for GDP, inflation, and poverty indicators.
"""

import streamlit as st
import pandas as pd
import requests
import plotly.express as px
import plotly.graph_objects as go

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="World Bank Economic Dashboard",
    page_icon="🌍",
    layout="wide",
)

# ── Constants ──────────────────────────────────────────────────────────────────
INDICATORS = {
    "GDP per Capita (USD)": "NY.GDP.PCAP.CD",
    "Inflation Rate (%)": "FP.CPI.TOTL.ZG",
    "Poverty Headcount (% below $2.15/day)": "SI.POV.DDAY",
    "Unemployment Rate (%)": "SL.UEM.TOTL.ZS",
    "Life Expectancy (years)": "SP.DYN.LE00.IN",
}

COUNTRY_GROUPS = {
    "G7 Nations": ["USA", "GBR", "DEU", "FRA", "JPN", "CAN", "ITA"],
    "BRICS": ["BRA", "RUS", "IND", "CHN", "ZAF"],
    "Central Asia": ["KAZ", "KGZ", "TJK", "TKM", "UZB"],
    "Southeast Asia": ["THA", "VNM", "IDN", "PHL", "MYS"],
    "Nordic Countries": ["SWE", "NOR", "DNK", "FIN", "ISL"],
}

# ── Data fetching ──────────────────────────────────────────────────────────────
@st.cache_data(ttl=3600)  # Cache for 1 hour so we don't hammer the API
def fetch_world_bank(indicator_code: str, countries: list[str], start_year: int, end_year: int) -> pd.DataFrame:
    """
    Fetch data from the World Bank API for multiple countries and a year range.
    Returns a tidy DataFrame with columns: country, year, value.
    """
    country_str = ";".join(countries)
    url = (
        f"https://api.worldbank.org/v2/country/{country_str}/indicator/{indicator_code}"
        f"?format=json&date={start_year}:{end_year}&per_page=1000"
    )

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()

        if len(data) < 2 or not data[1]:
            return pd.DataFrame()

        records = []
        for entry in data[1]:
            if entry["value"] is not None:
                records.append({
                    "country": entry["country"]["value"],
                    "country_code": entry["countryiso3code"],
                    "year": int(entry["date"]),
                    "value": float(entry["value"]),
                })

        return pd.DataFrame(records).sort_values("year")

    except Exception as e:
        st.error(f"Failed to fetch data: {e}")
        return pd.DataFrame()


# ── Header ─────────────────────────────────────────────────────────────────────
st.title("🌍 World Bank Economic Dashboard")
st.markdown(
    """
    Explore real-time economic indicators across countries using live data from the
    [World Bank Open Data API](https://data.worldbank.org/). Use the controls in the
    sidebar to filter by region, indicator, and year range.
    """
)
st.divider()

# ── Sidebar controls ───────────────────────────────────────────────────────────
st.sidebar.header("🎛️ Controls")

# 1. Indicator dropdown
selected_indicator_name = st.sidebar.selectbox(
    "Economic Indicator",
    options=list(INDICATORS.keys()),
    index=0,
    help="Choose which economic metric to explore.",
)
selected_indicator_code = INDICATORS[selected_indicator_name]

# 2. Country group dropdown
selected_group_name = st.sidebar.selectbox(
    "Country Group",
    options=list(COUNTRY_GROUPS.keys()),
    index=0,
    help="Compare a preset group of countries.",
)
selected_countries = COUNTRY_GROUPS[selected_group_name]

# 3. Year range slider
year_range = st.sidebar.slider(
    "Year Range",
    min_value=1990,
    max_value=2023,
    value=(2000, 2023),
    step=1,
    help="Drag to set the start and end year.",
)
start_year, end_year = year_range

# 4. Chart type toggle
chart_type = st.sidebar.radio(
    "Line Chart Style",
    options=["Lines", "Lines + Markers"],
    index=0,
)

st.sidebar.markdown("---")
st.sidebar.markdown(
    "**Data source:** [World Bank Open Data](https://data.worldbank.org/)  \n"
    "Updates every hour."
)

# ── Fetch data ─────────────────────────────────────────────────────────────────
with st.spinner("Fetching data from World Bank API..."):
    df = fetch_world_bank(selected_indicator_code, selected_countries, start_year, end_year)

if df.empty:
    st.warning("No data returned. Try a different indicator or year range — some indicators have sparse coverage.")
    st.stop()

# ── KPI summary row ────────────────────────────────────────────────────────────
st.subheader(f"📊 {selected_indicator_name} — {selected_group_name}")

latest_year = df["year"].max()
latest = df[df["year"] == latest_year]

cols = st.columns(len(latest))
for col, (_, row) in zip(cols, latest.iterrows()):
    # Find value from 5 years ago for delta
    prior = df[(df["country_code"] == row["country_code"]) & (df["year"] == latest_year - 5)]
    delta = None
    if not prior.empty:
        delta = round(row["value"] - prior.iloc[0]["value"], 2)
    col.metric(
        label=row["country"],
        value=f"{row['value']:,.1f}",
        delta=delta,
        delta_color="normal",
    )

st.caption(f"Metrics show {latest_year} values. Delta vs. {latest_year - 5}.")
st.divider()

# ── Chart 1: Line chart ────────────────────────────────────────────────────────
st.subheader("📈 Trend Over Time")

mode = "lines" if chart_type == "Lines" else "lines+markers"
fig_line = px.line(
    df,
    x="year",
    y="value",
    color="country",
    markers=(chart_type == "Lines + Markers"),
    labels={"year": "Year", "value": selected_indicator_name, "country": "Country"},
    color_discrete_sequence=px.colors.qualitative.Bold,
)
fig_line.update_traces(line=dict(width=2.5))
fig_line.update_layout(
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    yaxis=dict(gridcolor="#e0e0e0"),
    xaxis=dict(gridcolor="#e0e0e0"),
)
st.plotly_chart(fig_line, use_container_width=True)

# ── Chart 2: Bar chart (latest year) ──────────────────────────────────────────
st.subheader(f"📊 Country Comparison — {latest_year}")

fig_bar = px.bar(
    latest.sort_values("value", ascending=True),
    x="value",
    y="country",
    orientation="h",
    text="value",
    labels={"value": selected_indicator_name, "country": "Country"},
    color="value",
    color_continuous_scale="Blues",
)
fig_bar.update_traces(texttemplate="%{text:,.1f}", textposition="outside")
fig_bar.update_layout(
    coloraxis_showscale=False,
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    xaxis=dict(gridcolor="#e0e0e0"),
    yaxis=dict(gridcolor="rgba(0,0,0,0)"),
)
st.plotly_chart(fig_bar, use_container_width=True)

# ── Chart 3: World map ─────────────────────────────────────────────────────────
st.subheader(f"🗺️ World Map — {latest_year}")

# Fetch all countries for the selected year for a global map view
@st.cache_data(ttl=3600)
def fetch_global_snapshot(indicator_code: str, year: int) -> pd.DataFrame:
    url = (
        f"https://api.worldbank.org/v2/country/all/indicator/{indicator_code}"
        f"?format=json&date={year}&per_page=300"
    )
    try:
        r = requests.get(url, timeout=15)
        data = r.json()
        if len(data) < 2 or not data[1]:
            return pd.DataFrame()
        records = [
            {
                "country": e["country"]["value"],
                "country_code": e["countryiso3code"],
                "value": float(e["value"]),
            }
            for e in data[1]
            if e["value"] is not None and len(e.get("countryiso3code", "")) == 3
        ]
        return pd.DataFrame(records)
    except Exception:
        return pd.DataFrame()

with st.spinner("Loading world map data..."):
    df_global = fetch_global_snapshot(selected_indicator_code, latest_year)

if not df_global.empty:
    fig_map = px.choropleth(
        df_global,
        locations="country_code",
        color="value",
        hover_name="country",
        color_continuous_scale="YlOrRd",
        labels={"value": selected_indicator_name},
        title=f"{selected_indicator_name} by Country ({latest_year})",
    )
    fig_map.update_layout(
        geo=dict(showframe=False, showcoastlines=True, projection_type="natural earth"),
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=40, b=0),
    )
    st.plotly_chart(fig_map, use_container_width=True)
else:
    st.info("Map data unavailable for this indicator/year combination.")

# ── Raw data table ─────────────────────────────────────────────────────────────
with st.expander("🔍 View raw data table"):
    st.dataframe(
        df.pivot_table(index="year", columns="country", values="value").round(2),
        use_container_width=True,
    )
    st.download_button(
        label="⬇️ Download CSV",
        data=df.to_csv(index=False),
        file_name=f"worldbank_{selected_indicator_code}_{start_year}_{end_year}.csv",
        mime="text/csv",
    )
