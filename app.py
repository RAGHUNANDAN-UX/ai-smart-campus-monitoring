"""
AI-Powered Smart Campus Monitoring System

Prototype dashboard using simulated or uploaded classroom readings.
No ESP32 hardware or machine-learning service is connected.
"""

from io import BytesIO
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(
    page_title="AI Smart Campus",
    page_icon="🏫",
    layout="wide",
)


ROOMS = [
    {"Room": "Seminar Hall", "Capacity": 200},
    {"Room": "CSE Lab", "Capacity": 60},
    {"Room": "Room 102", "Capacity": 40},
]


def analyze_condition(row):
    reasons = []
    if row["Temperature C"] > 30:
        reasons.append("High temperature")
    elif row["Temperature C"] < 18:
        reasons.append("Low temperature")
    if row["Humidity %"] > 70:
        reasons.append("High humidity")
    elif row["Humidity %"] < 30:
        reasons.append("Low humidity")
    occupancy = row["Occupancy %"]
    if occupancy >= 85:
        reasons.append("Near capacity")
    elif occupancy <= 10:
        reasons.append("Very low occupancy")
    return "Normal" if not reasons else "Attention"


def room_recommendations(row):
    actions = []
    if row["Temperature C"] > 30:
        actions.append("Check cooling or ventilation.")
    if row["Temperature C"] < 18:
        actions.append("Review heating or room schedule.")
    if row["Humidity %"] > 70:
        actions.append("Check dehumidification or ventilation.")
    if row["Humidity %"] < 30:
        actions.append("Check humidity conditions.")
    if row["Occupancy %"] >= 85:
        actions.append("Check capacity and ventilation demand.")
    if row["Occupancy %"] <= 10:
        actions.append("Verify whether HVAC and lights can be reduced.")
    return " ".join(actions) if actions else "No exceptional condition detected."


@st.cache_data
def make_demo_data(seed=7):
    rng = np.random.default_rng(seed)
    rows = []
    for room in ROOMS:
        occupancy = rng.uniform(8, 98)
        temperature = rng.normal(26, 3)
        humidity = rng.normal(55, 12)
        rows.append(
            {
                "Room": room["Room"],
                "Capacity": room["Capacity"],
                "Occupancy %": round(float(np.clip(occupancy, 0, 100)), 1),
                "Temperature C": round(float(np.clip(temperature, 16, 38)), 1),
                "Humidity %": round(float(np.clip(humidity, 20, 90)), 1),
            }
        )
    frame = pd.DataFrame(rows)
    frame["Status"] = frame.apply(analyze_condition, axis=1)
    frame["Recommendation"] = frame.apply(room_recommendations, axis=1)
    return frame


def gauge(value, title, minimum, maximum, reference, suffix):
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            number={"suffix": suffix},
            title={"text": title},
            gauge={
                "axis": {"range": [minimum, maximum]},
                "bar": {"color": "#1677ff"},
                "steps": [
                    {"range": [minimum, reference[0]], "color": "#dbeafe"},
                    {"range": [reference[0], reference[1]], "color": "#dcfce7"},
                    {"range": [reference[1], maximum], "color": "#fee2e2"},
                ],
            },
        )
    )
    fig.update_layout(height=180, margin=dict(l=20, r=20, t=55, b=15))
    return fig


st.markdown(
    """
    <style>
    .stApp { background: #f6f8fc; }
    [data-testid="stMetric"] {
        background: white;
        border: 1px solid #e6eaf2;
        border-radius: 14px;
        padding: 16px;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05);
    }
    .demo-banner {
        background: #fff7ed;
        border: 1px solid #fed7aa;
        color: #9a3412;
        border-radius: 12px;
        padding: 12px 16px;
        margin-bottom: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("AI-Powered Smart Campus Monitoring")
st.caption("ESP32 + Python + IoT · classroom condition dashboard")
st.markdown(
    '<div class="demo-banner"><b>Prototype status:</b> readings are simulated or uploaded as static CSV data. '
    "This dashboard is not connected to ESP32 hardware, live sensors, or a deployed AI model.</div>",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Data source")
    source = st.radio(
        "Choose a reading source",
        ["Simulated rooms", "Upload CSV"],
    )
    st.divider()
    st.subheader("Alert thresholds")
    temp_low = st.number_input("Low temperature (°C)", 10, 25, 18)
    temp_high = st.number_input("High temperature (°C)", 25, 45, 30)
    humidity_low = st.number_input("Low humidity (%)", 10, 50, 30)
    humidity_high = st.number_input("High humidity (%)", 50, 95, 70)

    if source == "Simulated rooms":
        seed = st.slider("Demo variation", 1, 100, 7)


if source == "Simulated rooms":
    data = make_demo_data(seed)
else:
    st.subheader("Upload campus readings")
    st.write("Required columns: `Room`, `Temperature C`, `Humidity %`, and either `Occupancy %` or `People`.")
    sample = pd.DataFrame(
        [
            ["Seminar Hall", 28.4, 62, 35, 200],
            ["CSE Lab", 31.2, 74, 52, 60],
            ["Room 102", 24.1, 48, 8, 40],
        ],
        columns=["Room", "Temperature C", "Humidity %", "People", "Capacity"],
    )
    csv_bytes = sample.to_csv(index=False).encode("utf-8")
    st.download_button("Download sample CSV", csv_bytes, "campus-readings.csv", "text/csv")
    uploaded = st.file_uploader("Campus sensor data", type=["csv"])

    if uploaded is None:
        st.info("Upload a CSV to replace the demo readings.")
        data = make_demo_data(7)
    else:
        try:
            data = pd.read_csv(uploaded)
        except Exception:
            st.error("The uploaded CSV could not be read.")
            st.stop()

        required = {"Room", "Temperature C", "Humidity %"}
        if not required.issubset(data.columns):
            st.error("CSV must contain Room, Temperature C, and Humidity %.")
            st.stop()

        numeric_columns = ["Temperature C", "Humidity %"]
        if "Occupancy %" not in data.columns:
            if "People" not in data.columns:
                st.error("CSV must contain Occupancy % or People.")
                st.stop()
            if "Capacity" not in data.columns:
                st.error("For People data, include a Capacity column.")
                st.stop()
            numeric_columns += ["People", "Capacity"]

        for column in numeric_columns:
            data[column] = pd.to_numeric(data[column], errors="coerce")
        data = data.dropna(subset=required)

        if "Occupancy %" not in data.columns:
            data["Occupancy %"] = (
                data["People"] / data["Capacity"].replace(0, np.nan) * 100
            ).clip(0, 100)

        data["Occupancy %"] = pd.to_numeric(data["Occupancy %"], errors="coerce")
        data = data.dropna(subset=["Occupancy %"])
        if data.empty:
            st.error("No valid readings remain after CSV validation.")
            st.stop()


def threshold_status(row):
    low_temp = row["Temperature C"] < temp_low
    high_temp = row["Temperature C"] > temp_high
    low_humidity = row["Humidity %"] < humidity_low
    high_humidity = row["Humidity %"] > humidity_high
    if low_temp or high_temp or low_humidity or high_humidity:
        return "Attention"
    if row["Occupancy %"] >= 85 or row["Occupancy %"] <= 10:
        return "Attention"
    return "Normal"


data["Status"] = data.apply(threshold_status, axis=1)


def recommendation(row):
    actions = []
    if row["Temperature C"] < temp_low:
        actions.append("Review heating or room settings.")
    if row["Temperature C"] > temp_high:
        actions.append("Check cooling or ventilation.")
    if row["Humidity %"] < humidity_low:
        actions.append("Check humidity conditions.")
    if row["Humidity %"] > humidity_high:
        actions.append("Check ventilation or dehumidification.")
    if row["Occupancy %"] >= 85:
        actions.append("Check capacity and ventilation demand.")
    if row["Occupancy %"] <= 10:
        actions.append("Verify whether AC or lights can be reduced.")
    return " ".join(actions) if actions else "No threshold exception detected."


data["Recommendation"] = data.apply(recommendation, axis=1)

attention = int((data["Status"] == "Attention").sum())
average_temp = float(data["Temperature C"].mean())
average_humidity = float(data["Humidity %"].mean())
average_occ = float(data["Occupancy %"].mean())

c1, c2, c3, c4 = st.columns(4)
c1.metric("Rooms monitored", len(data))
c2.metric("Need attention", attention)
c3.metric("Average temperature", f"{average_temp:.1f} °C")
c4.metric("Average humidity", f"{average_humidity:.1f} %")

st.divider()

left, right = st.columns([1.65, 1])
with left:
    st.subheader("Room conditions")
    table = data[["Room", "Occupancy %", "Temperature C", "Humidity %", "Status"]].copy()
    table["Occupancy %"] = table["Occupancy %"].round(1)
    table["Temperature C"] = table["Temperature C"].round(1)
    table["Humidity %"] = table["Humidity %"].round(1)
    st.dataframe(table, hide_index=True, width="stretch")

with right:
    selected_room = st.selectbox("Inspect room", data["Room"].tolist())
    selected = data[data["Room"] == selected_room].iloc[0]
    st.metric("Occupancy", f"{selected['Occupancy %']:.1f} %")
    st.metric("Temperature", f"{selected['Temperature C']:.1f} °C")
    st.metric("Humidity", f"{selected['Humidity %']:.1f} %")

st.subheader("Room-by-room priority")
priority = data.sort_values(["Status", "Room"], ascending=[True, True])
for _, row in priority.iterrows():
    if row["Status"] == "Attention":
        st.error(f"**{row['Room']}** — {row['Recommendation']}")
    else:
        st.success(f"**{row['Room']}** — {row['Recommendation']}")

with st.expander("How the prototype analysis works"):
    st.markdown(
        """
- Temperature and humidity use configurable threshold checks.
- Occupancy uses the percentage in the CSV or `People / Capacity * 100`.
- The alert label is a **rule-based demonstration**, not a trained AI or ML prediction.
- ESP32 can later send JSON readings through an API or MQTT bridge.
- CSV and simulated values are not live campus measurements.
"""
    )

