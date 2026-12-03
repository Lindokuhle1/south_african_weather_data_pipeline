
from datetime import date, timedelta
from pathlib import Path

from dashboard.exports import (
    export_weather_csv,
    export_city_summary_csv,
)

import sys

import streamlit as st

# Ensure the project root is available for imports.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.components import (
    render_kpis,
    render_temperature_chart,
    render_humidity_chart,
    render_city_comparison,
    render_precipitation_chart,
    render_daily_weather_chart,
    render_data_quality,
    render_ingestion_status,
    render_weather_table,
)

from dashboard.queries import (
    get_weather_summary,
    get_weather_timeseries,
    get_daily_weather_trends,
    get_city_comparison,
    get_precipitation_analysis,
    get_ingestion_status,
    get_data_quality_summary,
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="South African Weather Analytics",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.title("South African Weather Analytics")

st.caption(
    "Weather monitoring, historical analysis and "
    "data pipeline performance."
)

st.divider()


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")

today = date.today()

start_date = st.sidebar.date_input(
    "Start Date",
    value=today - timedelta(days=7),
)

end_date = st.sidebar.date_input(
    "End Date",
    value=today,
)

if start_date > end_date:
    st.sidebar.error("Start date cannot be after end date.")
    st.stop()

# Add one day because the SQL end-date filter is exclusive.
query_end_date = end_date + timedelta(days=1)

city_options = [
    "All Cities",
    "Bloemfontein",
    "Cape Town",
    "Durban",
    "Johannesburg",
    "Pretoria",
]

selected_city = st.sidebar.selectbox(
    "Select City",
    city_options,
)

city_filter = (
    None if selected_city == "All Cities" else selected_city
)

st.sidebar.divider()

st.sidebar.caption(
    "Dates are interpreted in the database timestamp timezone."
)


# --------------------------------------------------
# DATABASE QUERIES
# --------------------------------------------------

@st.cache_data(ttl=60)
def load_dashboard_data(start, end, city):
    summary = get_weather_summary(start, end, city)
    timeseries = get_weather_timeseries(start, end, city)
    daily_trends = get_daily_weather_trends(start, end, city)
    city_comparison = get_city_comparison(start, end)
    precipitation = get_precipitation_analysis(start, end, city)
    ingestion_status = get_ingestion_status()
    data_quality = get_data_quality_summary()

    return (
        summary,
        timeseries,
        daily_trends,
        city_comparison,
        precipitation,
        ingestion_status,
        data_quality,
    )


try:
    (
        summary,
        timeseries,
        daily_trends,
        city_comparison,
        precipitation,
        ingestion_status,
        data_quality,
    ) = load_dashboard_data(
        start_date,
        query_end_date,
        city_filter,
    )

except Exception as error:
    st.error("Unable to load dashboard data.")
    st.exception(error)
    st.stop()


# --------------------------------------------------
# WEATHER OVERVIEW
# --------------------------------------------------

st.header("Weather Overview")

if summary.empty:
    st.warning("No weather summary data is available.")
else:
    render_kpis(summary)

st.divider()


# --------------------------------------------------
# WEATHER TRENDS
# --------------------------------------------------

st.header("Weather Trends")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Temperature")
    render_temperature_chart(timeseries)

with col2:
    st.subheader("Humidity")
    render_humidity_chart(timeseries)

st.divider()


# --------------------------------------------------
# CITY COMPARISON
# --------------------------------------------------

st.header("City Comparison")

render_city_comparison(city_comparison)

st.divider()


# --------------------------------------------------
# DAILY ANALYTICS
# --------------------------------------------------

st.header("Daily Weather Analytics")

col1, col2 = st.columns(2)

with col1:
    render_daily_weather_chart(daily_trends)

with col2:
    render_precipitation_chart(precipitation)

st.divider()


# --------------------------------------------------
# DATA QUALITY
# --------------------------------------------------

st.header("Data Quality")

render_data_quality(data_quality)

st.divider()


# --------------------------------------------------
# PIPELINE MONITORING
# --------------------------------------------------

st.header("Pipeline Monitoring")

render_ingestion_status(ingestion_status)

st.divider()


# --------------------------------------------------
# WEATHER DATA TABLE
# --------------------------------------------------

with st.expander("View Weather Measurements"):
    render_weather_table(timeseries)

st.caption(
    "South African Weather Data Pipeline | "
    "Powered by Python, PostgreSQL, Pandas, Streamlit and Plotly"
)



# --------------------------------------------------
# DATA EXPORT
# --------------------------------------------------

st.divider()

st.header("Export Data")

st.write(
    "Download weather measurements and city summaries "
    "using the currently selected filters."
)

col1, col2 = st.columns(2)

with col1:
    st.download_button(
        label="Download Weather Measurements",
        data=export_weather_csv(timeseries),
        file_name="weather_measurements.csv",
        mime="text/csv",
        disabled=timeseries.empty,
    )

with col2:
    st.download_button(
        label="Download City Summary",
        data=export_city_summary_csv(summary),
        file_name="weather_city_summary.csv",
        mime="text/csv",
        disabled=summary.empty,
    )
