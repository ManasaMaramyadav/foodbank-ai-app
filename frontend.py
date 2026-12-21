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

# ---------------- SIDEBAR ----------------
menu = st.sidebar.radio(
    "Navigation",
    ["🏠 Home", "📊 Predict", "📈 Dashboard", "📂 Upload Data", "ℹ️ About"]
)

# ---------------- HEADER ----------------
st.markdown("""
<h1 style='text-align:center;'>🍽️ FoodBank AI</h1>
<h3 style='text-align:center; color:#00f2fe;'>🚀 Intelligent Demand System</h3>
""", unsafe_allow_html=True)

# ---------------- HOME ----------------
if menu == "🏠 Home":
    st.title("Welcome 👋")
    st.write("Real-time AI system for smart food demand decisions.")
    /* Make all input labels clearly visible */
.stApp [data-testid="stWidgetLabel"] p {
    color: #FFFFFF !important;
    font-size: 16px !important;
    font-weight: 600 !important;
}

/* Number input and dropdown labels */
.stNumberInput label,
.stSelectbox label {
    color: #FFFFFF !important;
}

/* Improve input text visibility */
.stNumberInput input,
.stSelectbox div {
    font-weight: 500 !important;
}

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

    auto_mode = st.checkbox("⚡ Auto Predict (safe mode)")
    run_prediction = st.button("🚀 Predict")

    # -------- MANUAL PREDICTION --------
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

        st.session_state.last_input = payload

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

            # ---- DEMAND LEVEL ----
            if pred > avg:
                level = "HIGH 🔥"
                color = "#ff4b4b"
            elif pred < lag2:
                level = "LOW 📉"
                color = "#4dabf7"
            else:
                level = "MEDIUM ⚖️"
                color = "#ffd43b"

            st.markdown(f"""
            <div class="big-card" style="background:linear-gradient(135deg,#1f4037,#99f2c8);">
                📦 Predicted Demand
                <h1>{pred:.2f}</h1>
                <h3 style="color:{color};">{level}</h3>
            </div>
            """, unsafe_allow_html=True)

            # ---- GRAPH ----
            values = [lag3, lag2, prev_week, avg, pred]
            labels = ["Lag3", "Lag2", "Last Week", "Avg", "Predicted"]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=labels,
                y=values,
                mode='lines+markers'
            ))
            fig.update_layout(template="plotly_dark")

            st.plotly_chart(fig, use_container_width=True)

            # ---- SAVE HISTORY ----
            st.session_state.history.append({
                "Month": month,
                "Prediction": pred
            })

        else:
            st.error(res.text)

    # -------- AUTO PREDICT (FIXED) --------
    if auto_mode and st.session_state.last_input:

        st.info("⚡ Auto mode ON (safe, no rerun bug)")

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

        time.sleep(3)

# ---------------- DASHBOARD ----------------
elif menu == "📈 Dashboard":

    st.title("📊 Prediction History")

    if len(st.session_state.history) > 0:
        df = pd.DataFrame(st.session_state.history)

        st.dataframe(df, use_container_width=True)

        st.download_button(
            "⬇️ Download CSV",
            df.to_csv(index=False),
            "predictions.csv"
        )
    else:
        st.warning("No predictions yet. Go to Predict page first.")

# ---------------- UPLOAD ----------------
elif menu == "📂 Upload Data":

    st.title("📂 Upload Dataset")

    file = st.file_uploader("Upload CSV")

    if file:
        df = pd.read_csv(file)
        st.dataframe(df)
        st.success("File uploaded successfully!")

# ---------------- ABOUT ----------------
elif menu == "ℹ️ About":

    st.title("About This App")

    st.write("""
    This AI-powered system predicts demand using machine learning models deployed on Databricks.

    It uses historical patterns like:
    - Previous demand
    - Rolling averages
    - Lag features

    While demonstrated for food banks, this system can be extended to:
    - Retail demand forecasting
    - Inventory management
    - Supply chain optimization
    """)
