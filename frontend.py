import streamlit as st
import requests
import plotly.graph_objects as go
import pandas as pd

# ---------------- CONFIG ----------------
st.set_page_config(page_title="FoodBank AI", page_icon="🍽️", layout="wide")

# ---------------- STYLE ----------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(to right, #0f2027, #203a43, #2c5364);
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ---------------- TOKEN ----------------
TOKEN = st.secrets["DATABRICKS_TOKEN"]

DATABRICKS_URL = "https://dbc-dbf5f17f-0276.cloud.databricks.com/serving-endpoints/foodbank-demand-api/invocations"

# ---------------- SESSION ----------------
if "history" not in st.session_state:
    st.session_state.history = []

# ---------------- HEADER ----------------
st.markdown("<h1 style='text-align: center;'>🍽️ FoodBank AI Dashboard</h1>", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
menu = st.sidebar.radio("Navigation", ["🏠 Home", "📊 Predict", "📈 Dashboard", "ℹ️ About"])

# ---------------- HOME ----------------
if menu == "🏠 Home":
    st.title("Welcome 👋")
    st.write("AI-powered food demand forecasting system.")

# ---------------- PREDICT ----------------
elif menu == "📊 Predict":

    col1, col2 = st.columns(2)

    with col1:
        prev_week_items = st.number_input("Previous Week Items", value=1200)
        rolling_avg_items = st.number_input("Rolling Average Items", value=1300)
        avg_household_size = st.number_input("Avg Household Size", value=3.0)

    with col2:
        month = st.selectbox("Month", list(range(1, 13)))
        day_of_week = st.selectbox("Day of Week", list(range(1, 8)))
        lag_2 = st.number_input("Lag 2", value=1100)
        lag_3 = st.number_input("Lag 3", value=1000)

    if st.button("🚀 Predict Demand"):

        payload = {
            "prev_week_items": prev_week_items,
            "rolling_avg_items": rolling_avg_items,
            "avg_household_size": avg_household_size,
            "month": int(month),
            "day_of_week": int(day_of_week),
            "lag_2": lag_2,
            "lag_3": lag_3
        }

        headers = {
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json"
        }

        response = requests.post(
            DATABRICKS_URL,
            headers=headers,
            json={"dataframe_records": [payload]}
        )

        if response.status_code == 200:
            result = response.json()
            prediction = float(result["predictions"][0])

            # Metrics
            c1, c2, c3 = st.columns(3)
            c1.metric("📦 Demand", f"{prediction:.2f}")
            c2.metric("📅 Month", month)
            c3.metric("👨‍👩‍👧 Household Size", avg_household_size)

            # Confidence
            variance = abs(prev_week_items - rolling_avg_items)
            confidence = max(70, 100 - (variance / rolling_avg_items * 100))
            st.metric("🔍 Confidence", f"{confidence:.2f}%")

            # Insights
            st.markdown("### 🧠 Insights")

            if prediction > rolling_avg_items:
                st.success("High demand expected")
            elif prediction < lag_2:
                st.warning("Demand may decrease")
            else:
                st.info("Stable demand")

            # Graph
            values = [lag_3, lag_2, prev_week_items, rolling_avg_items, prediction]
            labels = ["Lag3", "Lag2", "Last Week", "Avg", "Predicted"]

            fig = go.Figure()
            fig.add_trace(go.Scatter(x=labels, y=values, mode='lines+markers'))
            fig.update_layout(template="plotly_dark")

            st.plotly_chart(fig)

            # History
            st.session_state.history.append({
                "Month": month,
                "Prediction": prediction
            })

        else:
            st.error(response.text)

# ---------------- DASHBOARD ----------------
elif menu == "📈 Dashboard":
    st.title("Prediction History")

    if len(st.session_state.history) > 0:
        df = pd.DataFrame(st.session_state.history)
        st.dataframe(df)

        st.download_button(
            "Download CSV",
            df.to_csv(index=False),
            "predictions.csv"
        )
    else:
        st.info("No data yet")

# ---------------- ABOUT ----------------
elif menu == "ℹ️ About":
    st.write("Built using Databricks + FastAPI + Streamlit")