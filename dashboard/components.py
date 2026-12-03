
import pandas as pd
import plotly.express as px
import streamlit as st


def render_kpis(summary):
    """Display high-level weather metrics."""

    total_records = int(summary["total_records"].sum())

    # Weight averages by the number of measurements per city.
    valid_temperature = summary.dropna(subset=["avg_temperature"])
    valid_humidity = summary.dropna(subset=["avg_humidity"])

    temperature = (
        (valid_temperature["avg_temperature"] *
         valid_temperature["total_records"]).sum()
        / valid_temperature["total_records"].sum()
        if not valid_temperature.empty
        and valid_temperature["total_records"].sum() > 0
        else None
    )

    humidity = (
        (valid_humidity["avg_humidity"] *
         valid_humidity["total_records"]).sum()
        / valid_humidity["total_records"].sum()
        if not valid_humidity.empty
        and valid_humidity["total_records"].sum() > 0
        else None
    )

    precipitation = summary["total_precipitation"].sum()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Records", f"{total_records:,}")
    col2.metric(
        "Average Temperature",
        f"{temperature:.2f} °C" if temperature is not None else "N/A"
    )
    col3.metric(
        "Average Humidity",
        f"{humidity:.2f}%" if humidity is not None else "N/A"
    )
    col4.metric(
        "Total Precipitation",
        f"{precipitation:.2f} mm"
    )


def render_temperature_chart(data):
    """Display temperature trends."""

    if data.empty:
        st.info("No temperature data available.")
        return

    fig = px.line(
        data,
        x="measured_at",
        y="temperature_c",
        color="city_name",
        title="Temperature Trends",
        labels={
            "measured_at": "Date",
            "temperature_c": "Temperature (°C)",
            "city_name": "City",
        },
    )

    fig.update_layout(hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)


def render_humidity_chart(data):
    """Display humidity trends."""

    if data.empty:
        st.info("No humidity data available.")
        return

    fig = px.line(
        data,
        x="measured_at",
        y="relative_humidity",
        color="city_name",
        title="Relative Humidity Trends",
        labels={
            "measured_at": "Date",
            "relative_humidity": "Humidity (%)",
            "city_name": "City",
        },
    )

    fig.update_layout(hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)


def render_city_comparison(data):
    """Compare average temperature between cities."""

    if data.empty:
        st.info("No city comparison data available.")
        return

    fig = px.bar(
        data,
        x="city_name",
        y="avg_temperature",
        title="Average Temperature by City",
        labels={
            "city_name": "City",
            "avg_temperature": "Temperature (°C)",
        },
        text_auto=True,
    )

    st.plotly_chart(fig, use_container_width=True)


def render_precipitation_chart(data):
    """Display daily precipitation totals."""

    if data.empty:
        st.info("No precipitation data available.")
        return

    fig = px.bar(
        data,
        x="measured_date",
        y="daily_precipitation",
        color="city_name",
        title="Daily Precipitation",
        labels={
            "measured_date": "Date",
            "daily_precipitation": "Precipitation (mm)",
            "city_name": "City",
        },
        barmode="group",
    )

    st.plotly_chart(fig, use_container_width=True)


def render_daily_weather_chart(data):
    """Display daily average weather trends."""

    if data.empty:
        st.info("No daily weather data available.")
        return

    fig = px.line(
        data,
        x="measured_date",
        y="avg_temperature",
        color="city_name",
        title="Daily Average Temperature",
        labels={
            "measured_date": "Date",
            "avg_temperature": "Temperature (°C)",
            "city_name": "City",
        },
    )

    st.plotly_chart(fig, use_container_width=True)


def render_data_quality(data):
    """Display data quality metrics."""

    if data.empty:
        st.info("No data quality information available.")
        return

    quality = data.iloc[0]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Measurements",
        f"{int(quality['total_records']):,}"
    )

    missing_total = sum([
        int(quality["missing_temperature"]),
        int(quality["missing_humidity"]),
        int(quality["missing_wind_speed"]),
        int(quality["missing_precipitation"]),
    ])

    invalid_total = sum([
        int(quality["invalid_temperature"]),
        int(quality["invalid_humidity"]),
        int(quality["invalid_wind_speed"]),
    ])

    col2.metric("Missing Values", f"{missing_total:,}")
    col3.metric("Invalid Values", f"{invalid_total:,}")


def render_ingestion_status(data):
    """Display pipeline ingestion status."""

    st.subheader("Pipeline Ingestion Status")

    if data.empty:
        st.info("No ingestion records available.")
        return

    st.dataframe(
        data,
        use_container_width=True,
        hide_index=True,
    )


def render_weather_table(data):
    """Display raw weather measurements."""

    st.subheader("Weather Measurements")

    if data.empty:
        st.info("No weather measurements available.")
        return

    st.dataframe(
        data,
        use_container_width=True,
        hide_index=True,
    )


def render_aggregated_temperature_chart(data, granularity):
    """Display temperature trends at the selected granularity."""

    if data.empty:
        st.info("No aggregated weather data available.")
        return

    fig = px.line(
        data,
        x="measured_period",
        y="avg_temperature",
        color="city_name",
        markers=True,
        title=f"Average Temperature ({granularity})",
        labels={
            "measured_period": "Period",
            "avg_temperature": "Temperature (°C)",
            "city_name": "City",
        },
    )

    fig.update_layout(hovermode="x unified")

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


def render_aggregated_humidity_chart(data, granularity):
    """Display humidity trends at the selected granularity."""

    if data.empty:
        st.info("No aggregated weather data available.")
        return

    fig = px.line(
        data,
        x="measured_period",
        y="avg_humidity",
        color="city_name",
        markers=True,
        title=f"Average Humidity ({granularity})",
        labels={
            "measured_period": "Period",
            "avg_humidity": "Humidity (%)",
            "city_name": "City",
        },
    )

    fig.update_layout(hovermode="x unified")

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

def render_aggregated_temperature_chart(data, granularity):
    import plotly.express as px
    import streamlit as st

    if data.empty:
        st.info("No aggregated temperature data available.")
        return

    fig = px.line(
        data,
        x="measured_period",
        y="avg_temperature",
        color="city_name",
        markers=True,
        title=f"Average Temperature - {granularity.title()}",
        labels={
            "measured_period": "Period",
            "avg_temperature": "Temperature (°C)",
            "city_name": "City"
        }
    )

    fig.update_layout(
        hovermode="x unified",
        legend_title="City"
    )

    st.plotly_chart(fig, use_container_width=True)

def render_aggregated_humidity_chart(data, granularity):
    import plotly.express as px
    import streamlit as st

    if data.empty:
        st.info("No aggregated humidity data available.")
        return

    fig = px.line(
        data,
        x="measured_period",
        y="avg_humidity",
        color="city_name",
        markers=True,
        title=f"Average Humidity - {granularity.title()}",
        labels={
            "measured_period": "Period",
            "avg_humidity": "Humidity (%)",
            "city_name": "City"
        }
    )

    fig.update_layout(
        hovermode="x unified",
        legend_title="City"
    )

    st.plotly_chart(fig, use_container_width=True)