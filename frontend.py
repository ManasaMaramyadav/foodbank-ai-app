
import streamlit as st
import requests
import plotly.graph_objects as go
import pandas as pd
import time

# ---------------- CONFIG ----------------
st.set_page_config(
    page_title="FoodBank AI",
    page_icon="🍽️",
    layout="wide"
)

# ---------------- STYLE ----------------
st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(
        to right,
        #0f2027,
        #203a43,
        #2c5364
    );
    color: white;
}

/* Make all input labels visible */
.stApp [data-testid="stWidgetLabel"] p {
    color: #FFFFFF !important;
    font-size: 16px !important;
    font-weight: 600 !important;
}

/* Number input and dropdown labels */
.stNumberInput label,
.stSelectbox label {
    color: #FFFFFF !important;
    font-weight: 600 !important;
}

/* Input text */
.stNumberInput input,
.stSelectbox div {
    font-weight: 500 !important;
}

/* Prediction result card */
.big-card {
    padding: 25px;
    border-radius: 20px;
    text-align: center;
    color: black;
    margin-top: 20px;
}

/* Button styling */
.stButton button {
    border-radius: 10px;
    font-weight: 600;
}

/* File uploader labels */
.stFileUploader label {
    color: white !important;
    font-weight: 600 !important;
}

</style>
""", unsafe_allow_html=True)


# ---------------- TOKEN ----------------
TOKEN = st.secrets["DATABRICKS_TOKEN"]

URL = (
    "https://dbc-dbf5f17f-0276.cloud.databricks.com"
    "/serving-endpoints/foodbank-demand-api/invocations"
)


# ---------------- SESSION ----------------
if "history" not in st.session_state:
    st.session_state.history = []

if "last_input" not in st.session_state:
    st.session_state.last_input = None


# ---------------- SIDEBAR ----------------
menu = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Home",
        "📊 Predict",
        "📈 Dashboard",
        "📂 Upload Data",
        "ℹ️ About"
    ]
)


# ---------------- HEADER ----------------
st.markdown("""
<h1 style='text-align:center;'>🍽️ FoodBank AI</h1>
<h3 style='text-align:center; color:#00f2fe;'>
🚀 Intelligent Demand System
</h3>
""", unsafe_allow_html=True)


# ==================================================
# HOME
# ==================================================

if menu == "🏠 Home":

    st.title("Welcome 👋")

    st.write(
        "Real-time AI system for smart food demand decisions."
    )

    st.markdown("""
    ### What This Application Does

    This application uses machine learning to forecast
    food bank demand based on historical demand patterns.

    **Main Features:**

    - Real-time demand prediction
    - Historical prediction dashboard
    - CSV dataset upload
    - Automated demand forecasting
    - Databricks model serving integration
    """)


# ==================================================
# PREDICT
# ==================================================

elif menu == "📊 Predict":

    st.markdown("""
    <h2 style='text-align:center; color:#00f2fe;'>
    🚀 Intelligent Demand System
    </h2>
    """, unsafe_allow_html=True)

    # -------- INPUT COLUMNS --------
    col1, col2 = st.columns(2)

    with col1:

        prev_week = st.number_input(
            "Previous Week Items",
            min_value=0,
            value=1200
        )

        avg = st.number_input(
            "Rolling Average",
            min_value=0,
            value=1300
        )

        household = st.number_input(
            "Average Household Size",
            min_value=0.0,
            value=3.0,
            step=0.1
        )

    with col2:

        month = st.selectbox(
            "Month",
            list(range(1, 13))
        )

        day = st.selectbox(
            "Day of Week",
            list(range(1, 8))
        )

        lag2 = st.number_input(
            "Lag 2",
            min_value=0,
            value=1100
        )

        lag3 = st.number_input(
            "Lag 3",
            min_value=0,
            value=1000
        )

    # -------- MANUAL PREDICTION BUTTON --------

    run_prediction = st.button(
        "🚀 Predict Demand"
    )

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

        try:

            with st.spinner("🔮 AI analyzing demand..."):

                res = requests.post(
                    URL,
                    headers=headers,
                    json={
                        "dataframe_records": [payload]
                    },
                    timeout=60
                )

            if res.status_code == 200:

                response_data = res.json()

                pred = float(
                    response_data["predictions"][0]
                )

                # -------- DEMAND LEVEL --------

                if pred > avg:

                    level = "HIGH 🔥"
                    color = "#ff4b4b"

                elif pred < lag2:

                    level = "LOW 📉"
                    color = "#4dabf7"

                else:

                    level = "MEDIUM ⚖️"
                    color = "#ffd43b"

                # -------- RESULT CARD --------

                st.markdown(f"""
                <div class="big-card"
                style="background:linear-gradient(
                135deg,#1f4037,#99f2c8);">

                    <h2>📦 Predicted Demand</h2>

                    <h1>{pred:,.2f}</h1>

                    <h3 style="color:{color};">
                    {level}
                    </h3>

                </div>
                """, unsafe_allow_html=True)

                # -------- GRAPH --------

                values = [
                    lag3,
                    lag2,
                    prev_week,
                    avg,
                    pred
                ]

                labels = [
                    "Lag 3",
                    "Lag 2",
                    "Previous Week",
                    "Rolling Average",
                    "Predicted"
                ]

                fig = go.Figure()

                fig.add_trace(
                    go.Scatter(
                        x=labels,
                        y=values,
                        mode="lines+markers",
                        name="Demand",
                        line=dict(width=3),
                        marker=dict(size=10)
                    )
                )

                fig.update_layout(
                    title="Demand Forecast Analysis",
                    xaxis_title="Demand Features",
                    yaxis_title="Items",
                    template="plotly_dark"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                # -------- SAVE HISTORY --------

                st.session_state.history.append({
                    "Month": month,
                    "Previous Week": prev_week,
                    "Rolling Average": avg,
                    "Prediction": pred
                })

            else:

                st.error(
                    f"Databricks API Error: {res.text}"
                )

        except requests.exceptions.RequestException as e:

            st.error(f"Connection Error: {e}")

        except (KeyError, ValueError, IndexError) as e:

            st.error(f"Prediction Response Error: {e}")

    # ==================================================
    # AUTO PREDICT - AT THE END
    # ==================================================

    st.markdown("---")

    st.subheader("⚡ Automatic Prediction")

    auto_mode = st.checkbox(
        "Enable Auto Predict (safe mode)"
    )

    if auto_mode:

        if st.session_state.last_input is None:

            st.info(
                "Please run one manual prediction first. "
                "Auto Predict will use your last input values."
            )

        else:

            st.info(
                "⚡ Auto Predict is enabled."
            )

            headers = {
                "Authorization": f"Bearer {TOKEN}",
                "Content-Type": "application/json"
            }

            try:

                with st.spinner("Updating prediction..."):

                    res = requests.post(
                        URL,
                        headers=headers,
                        json={
                            "dataframe_records": [
                                st.session_state.last_input
                            ]
                        },
                        timeout=60
                    )

                if res.status_code == 200:

                    pred = float(
                        res.json()["predictions"][0]
                    )

                    st.success(
                        f"🔄 Automatic Prediction: {pred:,.2f}"
                    )

                else:

                    st.error(
                        f"Auto Prediction Error: {res.text}"
                    )

            except requests.exceptions.RequestException as e:

                st.error(f"Connection Error: {e}")


# ==================================================
# DASHBOARD
# ==================================================

elif menu == "📈 Dashboard":

    st.title("📊 Prediction History")

    if len(st.session_state.history) > 0:

        df = pd.DataFrame(
            st.session_state.history
        )

        st.dataframe(
            df,
            use_container_width=True
        )

        st.download_button(
            label="⬇️ Download CSV",
            data=df.to_csv(index=False),
            file_name="predictions.csv",
            mime="text/csv"
        )

        # -------- HISTORY GRAPH --------

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=list(range(1, len(df) + 1)),
                y=df["Prediction"],
                mode="lines+markers",
                name="Predicted Demand"
            )
        )

        fig.update_layout(
            title="Prediction History",
            xaxis_title="Prediction Number",
            yaxis_title="Predicted Items",
            template="plotly_dark"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.warning(
            "No predictions yet. Go to Predict page first."
        )


# ==================================================
# UPLOAD DATA
# ==================================================

elif menu == "📂 Upload Data":

    st.title("📂 Upload Dataset")

    st.write(
        "Upload your historical food bank dataset in CSV format."
    )

    file = st.file_uploader(
        "Choose a CSV file",
        type=["csv"]
    )

    if file is not None:

        try:

            df = pd.read_csv(file)

            st.success(
                "File uploaded successfully!"
            )

            st.subheader("Dataset Preview")

            st.dataframe(
                df,
                use_container_width=True
            )

            st.subheader("Dataset Information")

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Total Rows",
                    df.shape[0]
                )

            with col2:

                st.metric(
                    "Total Columns",
                    df.shape[1]
                )

            st.subheader("Missing Values")

            st.dataframe(
                df.isnull().sum().reset_index().rename(
                    columns={
                        "index": "Column",
                        0: "Missing Values"
                    }
                ),
                use_container_width=True
            )

            st.download_button(
                "⬇️ Download Uploaded Dataset",
                data=df.to_csv(index=False),
                file_name="uploaded_foodbank_data.csv",
                mime="text/csv"
            )

        except Exception as e:

            st.error(
                f"Unable to read CSV file: {e}"
            )


# ==================================================
# ABOUT
# ==================================================

elif menu == "ℹ️ About":

    st.title("ℹ️ About This Application")

    st.write("""
    ## FoodBank AI - Intelligent Demand Forecasting System

    This AI-powered application predicts food bank demand
    using machine learning models deployed through Databricks.

    ### Technologies Used

    - Python
    - Streamlit
    - Databricks
    - PySpark
    - MLflow
    - REST API
    - Plotly
    - Pandas

    ### Feature Engineering

    - Previous week demand
    - Rolling averages
    - Lag variables
    - Average household size
    - Month
    - Day of week

    ### Application Features

    - Real-time demand prediction
    - Interactive prediction dashboard
    - CSV dataset upload and preview
    - Historical prediction tracking
    - Databricks model serving integration

    ### Objective

    The objective is to help food banks estimate
    future demand and make better inventory,
    resource allocation, and distribution decisions.
    """)

