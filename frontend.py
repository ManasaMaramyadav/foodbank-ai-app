import streamlit as st
import requests
import plotly.graph_objects as go
import pandas as pd

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="FoodBank AI", page_icon="🍽️", layout="wide")

# ---------------- BACKGROUND STYLE ----------------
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
st.markdown("""
<h1 style='text-align: center;'>🍽️ FoodBank AI Dashboard</h1>
<h3 style='text-align: center; color: #00f2fe;'>✨ Smart Demand Prediction</h3>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
menu = st.sidebar.radio("Navigation", ["🏠 Home", "📊 Predict", "📈 Dashboard", "ℹ️ About"])

# ---------------- HOME ----------------
if menu == "🏠 Home":
    st.title("Welcome 👋")
    st.write("AI-powered food demand forecasting system using Databricks.")

# ---------------- PREDICT ----------------
elif menu == "📊 Predict":

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        prev_week_items = st.number_input("Previous Week Items", value=1200)
        rolling_avg_items = st.number_input("Rolling Average Items", value=1300)
        avg_household_size = st.number_input("Avg Household Size", value=3.0)

    with col2:
        month = st.selectbox("Month", list(range(1, 13)))
        day_of_week = st.selectbox("Day of Week", list(range(1, 8)))
        lag_2 = st.number_input("Lag 2", value=1100)
        lag_3 = st.number_input("Lag 3", value=1000)

    predict_btn = st.button("🚀 Predict Demand", use_container_width=True)

    if predict_btn:

        with st.spinner("🔮 Predicting demand..."):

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

            # 🎯 BEAUTIFUL CARD
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #1f4037, #99f2c8);
                padding: 25px;
                border-radius: 20px;
                text-align: center;
                color: black;
                font-size: 22px;
                font-weight: bold;
                margin-top: 20px;
            ">
                📦 Predicted Demand<br><br>
                <span style="font-size: 50px;">{prediction:.2f}</span>
            </div>
            """, unsafe_allow_html=True)

            # 📊 METRICS
            c1, c2, c3 = st.columns(3)
            c1.metric("📅 Month", month)
            c2.metric("👨‍👩‍👧 Household Size", avg_household_size)

            # 🔍 Confidence
            variance = abs(prev_week_items - rolling_avg_items)
            confidence = max(70, 100 - (variance / rolling_avg_items * 100))
            c3.metric("🔍 Confidence", f"{confidence:.2f}%")

            # 🧠 INSIGHTS
            st.markdown("### 🧠 Insights")

            if prediction > rolling_avg_items:
                st.success("📈 High demand expected")
            elif prediction < lag_2:
                st.warning("📉 Demand may decrease")
            else:
                st.info("⚖️ Stable demand")

            # 📈 GRAPH
            values = [lag_3, lag_2, prev_week_items, rolling_avg_items, prediction]
            labels = ["Lag3", "Lag2", "Last Week", "Avg", "Predicted"]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=labels,
                y=values,
                mode='lines+markers',
                line=dict(width=3)
            ))
            fig.update_layout(template="plotly_dark", title="Demand Trend")

            st.plotly_chart(fig, use_container_width=True)

            # 📁 SAVE HISTORY
            st.session_state.history.append({
                "Month": month,
                "Prediction": prediction
            })

        else:
            st.error(f"Backend Error: {response.text}")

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
        st.info("No predictions yet")

# ---------------- ABOUT ----------------
elif menu == "ℹ️ About":

    st.title("About")

    st.write("""
    🚀 This is an AI-powered Food Demand Forecasting App  
    Built using:
    
    - Databricks ML Model  
    - Streamlit UI  
    - Real-time API integration  
    
    Designed for smart food distribution planning.
    """)
