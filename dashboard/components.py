
import streamlit as st
import plotly.express as px


def render_kpis(summary):
    """Render weather KPI metrics."""

    if summary.empty:
        st.warning("No weather data available for the selected filters.")
        return

    total_records = int(summary["total_records"].sum())

    average_temperature = summary["avg_temperature"].mean()
    average_humidity = summary["avg_humidity"].mean()
    total_precipitation = summary["total_precipitation"].sum()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Weather Records",
        f"{total_records:,}"
    )

    col2.metric(
        "Average Temperature",
        f"{average_temperature:.1f} °C"
        if average_temperature is not None else "N/A"
    )

    col3.metric(
        "Average Humidity",
        f"{average_humidity:.1f}%"
        if average_humidity is not None else "N/A"
    )

    col4.metric(
        "Total Precipitation",
        f"{total_precipitation:.1f} mm"
    )


def render_temperature_chart(data):
    if data.empty:
        st.info("No temperature data available.")
        return

    figure = px.line(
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

    figure.update_layout(
        hovermode="x unified",
        legend_title="City",
    )

    st.plotly_chart(figure, use_container_width=True)


def render_humidity_chart(data):
    if data.empty:
        st.info("No humidity data available.")
        return

    figure = px.line(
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

    figure.update_layout(hovermode="x unified")

    st.plotly_chart(figure, use_container_width=True)


def render_city_comparison(summary):
    if summary.empty:
        st.info("No city comparison data available.")
        return

    figure = px.bar(
        summary,
        x="city_name",
        y="avg_temperature",
        color="city_name",
        title="Average Temperature by City",
        labels={
            "city_name": "City",
            "avg_temperature": "Average Temperature (°C)",
        },
    )

    st.plotly_chart(figure, use_container_width=True)


def render_precipitation_chart(data):
    if data.empty:
        st.info("No precipitation data available.")
        return

    daily_data = (
        data.assign(
            measured_at=data["measured_at"].dt.date
        )
        .groupby(
            ["measured_at", "city_name"],
            as_index=False
        )["precipitation_mm"]
        .sum()
    )

    figure = px.bar(
        daily_data,
        x="measured_at",
        y="precipitation_mm",
        color="city_name",
        title="Daily Precipitation",
        labels={
            "measured_at": "Date",
            "precipitation_mm": "Precipitation (mm)",
            "city_name": "City",
        },
        barmode="group",
    )

    st.plotly_chart(figure, use_container_width=True)
