import streamlit as st
import requests
import plotly.graph_objects as go
import pandas as pd
import time

# ---------------- CONFIG ----------------
st.set_page_config(page_title="FoodBank AI", page_icon="🍽️", layout="wide")

# ---------------- STYLE ----------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(to right, #0f2027, #203a43, #2c5364);
    color: white;
}
.big-card {
    padding: 25px;
    border-radius: 20px;
    text-align: center;
    color: black;
}
</style>
""", unsafe_allow_html=True)

# ---------------- TOKEN ----------------
TOKEN = st.secrets["DATABRICKS_TOKEN"]

URL = "https://dbc-dbf5f17f-0276.cloud.databricks.com/serving-endpoints/foodbank-demand-api/invocations"

# ---------------- SESSION ----------------
if "history" not in st.session_state:
    st.session_state.history = []

if "last_input" not in st.session_state:
    st.session_state.last_input = None

# ---------------- HEADER ----------------
st.markdown("""
<h1 style='text-align:center;'>🍽️ FoodBank AI</h1>
<h3 style='text-align:center; color:#00f2fe;'>🚀 Intelligent Demand System</h3>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
menu = st.sidebar.radio(
    "Navigation",
    ["🏠 Home", "📊 Predict", "📈 Dashboard", "📂 Upload Data", "ℹ️ About"]
)

# ---------------- HOME ----------------
if menu == "🏠 Home":
    st.title("Welcome 👋")
    st.write("Real-time AI system for smart food demand decisions.")

# ---------------- PREDICT ----------------
elif menu == "📊 Predict":

    col1, col2 = st.columns(2)

    with col1:
        prev_week = st.number_input("Previous Week", 1200)
        avg = st.number_input("Rolling Avg", 1300)
        household = st.number_input("Household Size", 3.0)

    with col2:
        month = st.selectbox("Month", list(range(1, 13)))
        day = st.selectbox("Day of Week", list(range(1, 8)))
        lag2 = st.number_input("Lag 2", 1100)
        lag3 = st.number_input("Lag 3", 1000)

    auto_mode = st.checkbox("⚡ Auto Predict (simulated real-time)")
    run_prediction = st.button("🚀 Predict")

    # ---------------- MANUAL PREDICT ----------------
    if run_prediction:

        payload = {
            "prev_week_items": prev_week,
            "rolling_avg_items": avg,
            "avg_household_size": household,
            "month": int(month),
            "day_of_week": int(day),
            "lag_2": lag2,
            "lag_3": lag3
        }

        st.session_state.last_input = payload  # store for auto mode

        headers = {
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json"
        }

        with st.spinner("🔮 AI analyzing demand..."):
            res = requests.post(
                URL,
                headers=headers,
                json={"dataframe_records": [payload]}
            )

        if res.status_code == 200:

            pred = float(res.json()["predictions"][0])

            # ---------------- DEMAND LEVEL ----------------
            if pred > avg:
                level = "HIGH 🔥"
                color = "#ff4b4b"
                arrow = "⬆️"
            elif pred < lag2:
                level = "LOW 📉"
                color = "#4dabf7"
                arrow = "⬇️"
            else:
                level = "MEDIUM ⚖️"
                color = "#ffd43b"
                arrow = "➡️"

            # ---------------- MAIN CARD ----------------
            st.markdown(f"""
            <div class="big-card" style="background:linear-gradient(135deg,#1f4037,#99f2c8);">
                📦 Predicted Demand
                <h1>{pred:.2f}</h1>
                <h3 style="color:{color};">{level} {arrow}</h3>
            </div>
            """, unsafe_allow_html=True)

            # ---------------- KPI CARDS ----------------
            c1, c2, c3 = st.columns(3)
            c1.metric("📅 Month", month)
            c2.metric("👨‍👩‍👧 Household", household)
            c3.metric("📊 Avg Demand", avg)

            # ---------------- ALERT SYSTEM ----------------
            st.markdown("### 🚨 Alerts")

            if pred > avg:
                st.error("⚠️ High Demand Spike! Prepare extra food.")
            elif pred < lag2:
                st.success("✅ Low demand — reduce supply.")
            else:
                st.info("ℹ️ Demand stable.")

            # ---------------- CONFIDENCE ----------------
            variance = abs(prev_week - avg)
            confidence = max(70, 100 - (variance / avg * 100))

            st.markdown("### 🔍 Confidence Level")
            st.progress(int(confidence))

            # ---------------- GRAPH ----------------
            values = [lag3, lag2, prev_week, avg, pred]
            labels = ["Lag3", "Lag2", "Last Week", "Avg", "Predicted"]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=labels,
                y=values,
                mode='lines+markers',
                line=dict(width=4)
            ))

            fig.update_layout(
                template="plotly_dark",
                title="📈 Demand Trend Analysis"
            )

            st.plotly_chart(fig, use_container_width=True)

            # ---------------- INPUT SUMMARY ----------------
            st.markdown("### 📊 Input Summary")

            st.write({
                "Previous Week": prev_week,
                "Rolling Avg": avg,
                "Lag 2": lag2,
                "Lag 3": lag3,
                "Month": month,
                "Day": day
            })

            # ---------------- MODEL INSIGHT ----------------
            st.markdown("### 🧠 Model Insight")

            st.info("""
            Prediction is based on historical demand patterns including 
            previous week demand, rolling average, and lag features.
            The model balances short-term trends with seasonal behavior.
            """)

            # ---------------- ANOMALY DETECTION ----------------
            if lag2 > avg * 2:
                st.warning("⚠️ Unusual spike detected in Lag2 data")

            # ---------------- HISTORY ----------------
            st.session_state.history.append({
                "Month": month,
                "Prediction": pred
            })

        else:
            st.error(f"Backend Error: {res.text}")

    # ---------------- AUTO PREDICT (NOW LAST) ----------------
    if auto_mode and st.session_state.last_input:

        st.info("⚡ Auto mode ON (runs after manual prediction)")

        time.sleep(3)

        headers = {
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json"
        }

        res = requests.post(
            URL,
            headers=headers,
            json={"dataframe_records": [st.session_state.last_input]}
        )

        if res.status_code == 200:
            pred = float(res.json()["predictions"][0])
            st.success(f"🔄 Auto Prediction: {pred:.2f}")

        st.rerun()
