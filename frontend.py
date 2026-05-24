import streamlit as st
import requests
import os

st.set_page_config(page_title="FoodBank AI", layout="wide")

# 🔐 Load backend URL from env
BACKEND_URL = os.getenv("BACKEND_URL")

st.title("🍽️ FoodBank AI Dashboard")

# Inputs
col1, col2 = st.columns(2)

with col1:
    prev_week = st.number_input("Previous Week Items", value=1200)
    rolling_avg = st.number_input("Rolling Average", value=1300)
    household_size = st.number_input("Household Size", value=3.0)

with col2:
    month = st.selectbox("Month", list(range(1, 13)))
    day = st.selectbox("Day of Week", list(range(1, 8)))
    lag2 = st.number_input("Lag 2", value=1100)
    lag3 = st.number_input("Lag 3", value=1000)

# Predict Button
if st.button("🚀 Predict Demand"):
    data = {
        "prev_week_items": prev_week,
        "rolling_avg_items": rolling_avg,
        "avg_household_size": household_size,
        "month": month,
        "day_of_week": day,
        "lag_2": lag2,
        "lag_3": lag3
    }

    try:
        response = requests.post(f"{BACKEND_URL}/predict", json=data)
        result = response.json()

        st.success("Prediction Successful ✅")
        st.write(result)

    except Exception as e:
        st.error(f"Error: {e}")
