
from datetime import date, timedelta
from pathlib import Path
from turtle import pd
from dashboard.queries import get_weather_date_range
from dashboard.queries import (
    # Keep your existing imports
    get_weather_aggregated,
)

from dashboard.components import (
    render_aggregated_temperature_chart,
    render_aggregated_humidity_chart,
)

from dashboard.queries import (
    get_weather_summary,
    get_weather_timeseries,
    get_daily_weather_trends,
    get_city_comparison,
    get_precipitation_analysis,
    get_ingestion_status,
    get_data_quality_summary,
    get_weather_aggregated,
)

from dashboard.exports import (
    export_weather_csv,
    export_city_summary_csv,
)

from dashboard.queries import (
    get_weather_measurements_paginated,
    get_weather_measurements_count,
)

import sys

import streamlit as st


date_range_data = get_weather_date_range()

if date_range_data.empty or date_range_data.iloc[0]["min_date"] is None:
    st.warning("No weather data is available.")
    st.stop()

min_available_date = pd.to_datetime(
    date_range_data.iloc[0]["min_date"]
).date()

max_available_date = pd.to_datetime(
    date_range_data.iloc[0]["max_date"]
).date()


@st.cache_data(ttl=60)
def load_aggregated_weather(start, end, city, interval):
    return get_weather_aggregated(
        start_date=start,
        end_date=end,
        city=city,
        interval=interval
    )

@st.cache_data(ttl=60)
def load_aggregated_weather(start, end, city, interval):
    return get_weather_aggregated(
        start_date=start,
        end_date=end,
        city=city,
        interval=interval,
    )


st.sidebar.subheader("Chart Configuration")

aggregation_options = {
    "Hourly": "hour",
    "Daily": "day",
    "Weekly": "week",
    "Monthly": "month",
}

selected_granularity = st.sidebar.selectbox(
    "Aggregation Interval",
    options=list(aggregation_options.keys()),
    index=1,
)

aggregation_interval = aggregation_options[selected_granularity]


@st.cache_data(ttl=60)
def load_weather_page(start, end, city, page, page_size):
    return get_weather_measurements_paginated(
        start_date=start,
        end_date=end,
        city=city,
        page=page,
        page_size=page_size,
    )


@st.cache_data(ttl=60)
def load_weather_count(start, end, city):
    result = get_weather_measurements_count(
        start_date=start,
        end_date=end,
        city=city,
    )

    return int(result.iloc[0]["total_records"])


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


# --------------------------------------------------
# PAGINATED WEATHER MEASUREMENTS
# --------------------------------------------------

st.header("Weather Measurements")

page_size = st.selectbox(
    "Records per page",
    options=[25, 50, 100, 250],
    index=2,
)

try:
    total_records = load_weather_count(
        start_date,
        query_end_date,
        city_filter,
    )

    total_pages = max(
        1,
        (total_records + page_size - 1) // page_size,
    )

    if "weather_page" not in st.session_state:
        st.session_state.weather_page = 1

    if st.session_state.weather_page > total_pages:
        st.session_state.weather_page = total_pages

    col1, col2, col3 = st.columns([1, 2, 1])

    with col1:
        if st.button(
            "Previous",
            disabled=st.session_state.weather_page <= 1,
        ):
            st.session_state.weather_page -= 1
            st.rerun()

    with col2:
        st.write(
            f"Page {st.session_state.weather_page} "
            f"of {total_pages}"
        )

    with col3:
        if st.button(
            "Next",
            disabled=st.session_state.weather_page >= total_pages,
        ):
            st.session_state.weather_page += 1
            st.rerun()

    weather_page = load_weather_page(
        start_date,
        query_end_date,
        city_filter,
        st.session_state.weather_page,
        page_size,
    )

    render_weather_table(weather_page)

    st.caption(
        f"{total_records:,} matching records. "
        f"Displaying up to {page_size} records per page."
    )

except Exception as error:
    st.error("Unable to load paginated weather measurements.")
    st.exception(error)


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

try:
    aggregated_weather = load_aggregated_weather(
        start_date,
        query_end_date,
        city_filter,
        aggregation_interval,
    )
except Exception as error:
    st.error("Unable to load aggregated weather data.")
    st.exception(error)
    st.stop()


try:
    aggregated_weather = load_aggregated_weather(
        start_date,
        end_date,
        selected_city,
        aggregation_interval
    )
except Exception as error:
    st.error(f"Could not load aggregated weather data: {error}")
    aggregated_weather = pd.DataFrame()

st.subheader("Aggregated Weather Trends")

render_aggregated_temperature_chart(
    aggregated_weather,
    selected_granularity
)

render_aggregated_humidity_chart(
    aggregated_weather,
    selected_granularity
)