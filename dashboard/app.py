
import streamlit as st
from datetime import date, timedelta

from dashboard.queries import (
    get_weather_summary,
    get_weather_timeseries,
    get_ingestion_status,
)

from dashboard.components import (
    render_kpis,
    render_temperature_chart,
    render_humidity_chart,
    render_city_comparison,
    render_precipitation_chart,
)


st.set_page_config(
    page_title="South African Weather Analytics",
    page_icon="🌦️",
    layout="wide",
)

st.title("South African Weather Analytics")
st.caption("Historical weather monitoring and analytics platform")


# Sidebar filters
st.sidebar.header("Dashboard Filters")

cities = [
    "All Cities",
    "Cape Town",
    "Johannesburg",
    "Durban",
    "Pretoria",
    "Bloemfontein",
]

selected_city = st.sidebar.selectbox(
    "Select City",
    cities,
)

selected_dates = st.sidebar.date_input(
    "Date Range",
    value=(
        date.today() - timedelta(days=7),
        date.today(),
    ),
)

if len(selected_dates) == 2:
    start_date, end_date = selected_dates
else:
    start_date = None
    end_date = None

city_filter = (
    None if selected_city == "All Cities"
    else selected_city
)

end_date_exclusive = (
    end_date + timedelta(days=1)
    if end_date else None
)


# Retrieve data
try:
    summary = get_weather_summary(
        start_date=start_date,
        end_date=end_date_exclusive,
        city=city_filter,
    )

    weather_data = get_weather_timeseries(
        start_date=start_date,
        end_date=end_date_exclusive,
        city=city_filter,
    )

    ingestion_status = get_ingestion_status()

except Exception as error:
    st.error(f"Unable to load dashboard data: {error}")
    st.stop()


# KPI section
st.subheader("Weather Overview")
render_kpis(summary)

st.divider()


# Temperature and humidity
left, right = st.columns(2)

with left:
    render_temperature_chart(weather_data)

with right:
    render_humidity_chart(weather_data)


st.divider()


# City comparison
st.subheader("City Comparison")
render_city_comparison(summary)


# Precipitation
st.subheader("Precipitation Analysis")
render_precipitation_chart(weather_data)


st.divider()


# Ingestion monitoring
st.subheader("Pipeline Monitoring")

if ingestion_status.empty:
    st.info("No ingestion history available.")
else:
    st.dataframe(
        ingestion_status,
        use_container_width=True,
        hide_index=True,
    )

st.caption("Data source: Open-Meteo")
