import streamlit as st
import requests
import os

st.set_page_config(page_title="FoodBank AI", layout="wide")

# 🔐 Backend URL from environment
BACKEND_URL = os.getenv("BACKEND_URL")

st.title("🍽️ FoodBank Demand Prediction")

# ---------------- INPUTS ----------------
col1, col2 = st.columns(2)

with col1:
    prev_week = st.number_input("Previous Week Items", value=200)
    rolling_avg = st.number_input("Rolling Average", value=220)
    household = st.number_input("Household Size", value=3.0)

with col2:
    month = st.selectbox("Month", list(range(1, 13)))
    day = st.selectbox("Day of Week", list(range(1, 8)))
    lag2 = st.number_input("Lag 2", value=210)
    lag3 = st.number_input("Lag 3", value=190)

# ---------------- PREDICTION ----------------
if st.button("🚀 Predict Demand"):
    data = {
        "prev_week_items": prev_week,
        "rolling_avg_items": rolling_avg,
        "avg_household_size": household,
        "month": month,
        "day_of_week": day,
        "lag_2": lag2,
        "lag_3": lag3
    }

    try:
        response = requests.post(f"{BACKEND_URL}/predict", json=data)
        result = response.json()

        if "error" in result:
            st.error(result["error"])
        else:
            st.success("Prediction Successful ✅")
            st.json(result)

    except Exception as e:
        st.error(f"Error: {e}")
