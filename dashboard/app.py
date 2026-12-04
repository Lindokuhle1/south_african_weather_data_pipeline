
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st


# --------------------------------------------------
# PROJECT PATH
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# --------------------------------------------------
# PROJECT IMPORTS
# --------------------------------------------------

from dashboard.admin import render_admin_dashboard

from dashboard.auth_ui import (
    render_login_page,
    render_activation_page,
    render_logout_button,
)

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
    render_aggregated_temperature_chart,
    render_aggregated_humidity_chart,
)

from dashboard.exports import (
    export_weather_csv,
    export_city_summary_csv,
)

from dashboard.queries import (
    get_weather_date_range,
    get_weather_summary,
    get_weather_timeseries,
    get_daily_weather_trends,
    get_city_comparison,
    get_precipitation_analysis,
    get_ingestion_status,
    get_data_quality_summary,
    get_weather_aggregated,
    get_weather_measurements_paginated,
    get_weather_measurements_count,
)

from src.auth.permissions import (
    Permission,
    has_permission,
)

from src.auth.repository import (
    get_user_city_ids,
    get_all_cities,
)


# --------------------------------------------------
# PAGE CONFIGURATION
# Must be the first Streamlit command
# --------------------------------------------------

st.set_page_config(
    page_title="South African Weather Analytics",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

if "user" not in st.session_state:
    st.session_state["user"] = None

if "auth_page" not in st.session_state:
    st.session_state["auth_page"] = "login"

if "weather_page" not in st.session_state:
    st.session_state["weather_page"] = 1


# --------------------------------------------------
# AUTHENTICATION GUARD
# --------------------------------------------------

if not st.session_state["authenticated"]:

    st.markdown(
        """
        <style>
            [data-testid="stSidebar"] {
                display: none;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    auth_page = st.session_state.get(
        "auth_page",
        "login",
    )

    if auth_page == "activate":

        activation_token = st.query_params.get("token")

        render_activation_page(activation_token)

    else:

        render_login_page()

    st.stop()


# --------------------------------------------------
# AUTHENTICATED USER
# --------------------------------------------------

current_user = st.session_state["user"]


# --------------------------------------------------
# USER INFORMATION
# --------------------------------------------------

st.sidebar.success(
    f"Logged in as: {current_user['email']}"
)

st.sidebar.caption(
    f"Role: {current_user['role'].title()}"
)

st.sidebar.divider()


# --------------------------------------------------
# APPLICATION NAVIGATION
# --------------------------------------------------

page_options = ["Weather Dashboard"]

if has_permission(current_user, Permission.VIEW_USERS):
    page_options.append("User Administration")

if "app_navigation" not in st.session_state:
    st.session_state["app_navigation"] = "Weather Dashboard"

if st.session_state["app_navigation"] not in page_options:
    st.session_state["app_navigation"] = "Weather Dashboard"

selected_page = st.sidebar.radio(
    "Navigation",
    options=page_options,
    key="app_navigation",
)

st.sidebar.divider()

render_logout_button()


# --------------------------------------------------
# PAGE ROUTING
# --------------------------------------------------

if selected_page == "User Administration":

    if has_permission(current_user, Permission.VIEW_USERS):
        render_admin_dashboard(current_user)

    else:
        st.error(
            "You do not have permission to access this page."
        )

    st.stop()


# --------------------------------------------------
# CITY ACCESS CONTROL
# Only resolve weather permissions after page routing.
# This allows administrators to manage users even if
# they have not been assigned weather-data access.
# --------------------------------------------------

is_super_admin = current_user["role"] == "super_admin"

try:

    if is_super_admin:

        # Empty list is intentional.
        # The SQL query uses is_super_admin to allow all cities.
        allowed_city_ids = []

    else:

        allowed_city_ids = get_user_city_ids(
            current_user["user_id"]
        )

    all_cities = get_all_cities()

    if is_super_admin:

        accessible_cities = all_cities

    else:

        assigned_city_ids = set(allowed_city_ids)

        accessible_cities = [
            city
            for city in all_cities
            if city["city_id"] in assigned_city_ids
        ]

except Exception as error:

    st.error(
        "Unable to resolve your city access permissions."
    )

    st.exception(error)
    st.stop()


# --------------------------------------------------
# DENY USERS WITHOUT CITY ASSIGNMENTS
# --------------------------------------------------

if not is_super_admin and not accessible_cities:

    st.warning(
        "Your account has not been assigned access to any city. "
        "Contact an administrator."
    )

    st.stop()


# --------------------------------------------------
# ACCESSIBLE CITY NAMES
# --------------------------------------------------

accessible_city_names = [
    city["city_name"]
    for city in accessible_cities
]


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
# DATABASE DATE RANGE
# --------------------------------------------------

try:

    date_range_data = get_weather_date_range(
        allowed_city_ids=allowed_city_ids,
        is_super_admin=is_super_admin,
    )

    if (
        date_range_data.empty
        or date_range_data.iloc[0]["min_date"] is None
    ):

        st.warning(
            "No weather data is currently available "
            "for your assigned cities."
        )

        st.stop()

    min_available_date = pd.to_datetime(
        date_range_data.iloc[0]["min_date"]
    ).date()

    max_available_date = pd.to_datetime(
        date_range_data.iloc[0]["max_date"]
    ).date()

except Exception as error:

    st.error(
        "Unable to retrieve the available weather date range."
    )

    st.exception(error)
    st.stop()


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")

today = date.today()

default_end_date = min(
    today,
    max_available_date,
)

default_start_date = max(
    min_available_date,
    default_end_date - timedelta(days=7),
)

start_date = st.sidebar.date_input(
    "Start Date",
    value=default_start_date,
    min_value=min_available_date,
    max_value=max_available_date,
)

end_date = st.sidebar.date_input(
    "End Date",
    value=default_end_date,
    min_value=min_available_date,
    max_value=max_available_date,
)

if start_date > end_date:

    st.sidebar.error(
        "Start date cannot be after end date."
    )

    st.stop()


# SQL end-date filtering is exclusive.
query_end_date = end_date + timedelta(days=1)


# --------------------------------------------------
# CITY FILTER
# --------------------------------------------------

city_options = [
    "All Cities",
    *accessible_city_names,
]

selected_city = st.sidebar.selectbox(
    "Select City",
    options=city_options,
    key="weather_city_filter",
)

city_filter = (
    None
    if selected_city == "All Cities"
    else selected_city
)


# --------------------------------------------------
# CHART CONFIGURATION
# --------------------------------------------------

st.sidebar.divider()

st.sidebar.subheader(
    "Chart Configuration"
)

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

aggregation_interval = aggregation_options[
    selected_granularity
]


# --------------------------------------------------
# DATABASE QUERY FUNCTIONS
# --------------------------------------------------

@st.cache_data(ttl=60)
def load_dashboard_data(
    start,
    end,
    city,
    user_id,
    allowed_city_ids,
    is_super_admin,
):

    access_scope = {
        "allowed_city_ids": list(allowed_city_ids),
        "is_super_admin": is_super_admin,
    }

    summary = get_weather_summary(
        start,
        end,
        city,
        **access_scope,
    )

    timeseries = get_weather_timeseries(
        start,
        end,
        city,
        **access_scope,
    )

    daily_trends = get_daily_weather_trends(
        start,
        end,
        city,
        **access_scope,
    )

    city_comparison = get_city_comparison(
        start,
        end,
        allowed_city_ids=allowed_city_ids,
        is_super_admin=is_super_admin,
    )

    precipitation = get_precipitation_analysis(
        start,
        end,
        city,
        **access_scope,
    )

    ingestion_status = get_ingestion_status(
        **access_scope,
    )

    data_quality = get_data_quality_summary(
        **access_scope,
    )

    return (
        summary,
        timeseries,
        daily_trends,
        city_comparison,
        precipitation,
        ingestion_status,
        data_quality,
    )


@st.cache_data(ttl=60)
def load_aggregated_weather(
    start,
    end,
    city,
    interval,
    user_id,
    allowed_city_ids,
    is_super_admin,
):

    return get_weather_aggregated(
        start_date=start,
        end_date=end,
        city=city,
        interval=interval,
        allowed_city_ids=allowed_city_ids,
        is_super_admin=is_super_admin,
    )


@st.cache_data(ttl=60)
def load_weather_page(
    start,
    end,
    city,
    page,
    page_size,
    user_id,
    allowed_city_ids,
    is_super_admin,
):

    return get_weather_measurements_paginated(
        start_date=start,
        end_date=end,
        city=city,
        page=page,
        page_size=page_size,
        allowed_city_ids=allowed_city_ids,
        is_super_admin=is_super_admin,
    )


@st.cache_data(ttl=60)
def load_weather_count(
    start,
    end,
    city,
    user_id,
    allowed_city_ids,
    is_super_admin,
):

    result = get_weather_measurements_count(
        start_date=start,
        end_date=end,
        city=city,
        allowed_city_ids=allowed_city_ids,
        is_super_admin=is_super_admin,
    )

    if result.empty:
        return 0

    return int(
        result.iloc[0]["total_records"]
    )


# --------------------------------------------------
# LOAD DASHBOARD DATA
# --------------------------------------------------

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
        current_user["user_id"],
        allowed_city_ids,
        is_super_admin,
    )

except Exception as error:

    st.error(
        "Unable to load dashboard data."
    )

    st.exception(error)
    st.stop()


# --------------------------------------------------
# WEATHER OVERVIEW
# --------------------------------------------------

st.header("Weather Overview")

if summary.empty:

    st.warning(
        "No weather summary data is available."
    )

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
        current_user["user_id"],
        allowed_city_ids,
        is_super_admin,
    )

    total_pages = max(
        1,
        (total_records + page_size - 1) // page_size,
    )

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
        current_user["user_id"],
        allowed_city_ids,
        is_super_admin,
    )

    render_weather_table(weather_page)

    st.caption(
        f"{total_records:,} matching records. "
        f"Displaying up to {page_size} records per page."
    )

except Exception as error:

    st.error(
        "Unable to load paginated weather measurements."
    )

    st.exception(error)


st.divider()


# --------------------------------------------------
# DATA EXPORT
# Export data comes from already-scoped dashboard queries.
# --------------------------------------------------

if has_permission(
    current_user,
    Permission.EXPORT_REPORTS,
):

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

else:

    st.info(
        "Your account does not have permission to export reports."
    )

st.divider()


# --------------------------------------------------
# AGGREGATED WEATHER TRENDS
# --------------------------------------------------

st.header("Aggregated Weather Trends")

try:

    aggregated_weather = load_aggregated_weather(
        start_date,
        query_end_date,
        city_filter,
        aggregation_interval,
        current_user["user_id"],
        allowed_city_ids,
        is_super_admin,
    )

    if aggregated_weather.empty:

        st.info(
            "No aggregated weather data is available "
            "for the selected filters."
        )

    else:

        render_aggregated_temperature_chart(
            aggregated_weather,
            selected_granularity,
        )

        render_aggregated_humidity_chart(
            aggregated_weather,
            selected_granularity,
        )

except Exception as error:

    st.error(
        "Unable to load aggregated weather data."
    )

    st.exception(error)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "South African Weather Data Pipeline | "
    "Powered by Python, PostgreSQL, Pandas, "
    "Streamlit and Plotly"
)
