
import streamlit as st
import requests
import plotly.graph_objects as go
import pandas as pd

# ---------------- CONFIG ----------------
st.set_page_config(
    page_title="FoodBank AI",
    page_icon="🍽️",
    layout="wide"
)

# ---------------- STYLE ----------------
st.markdown("""
<style>

.stApp {
    background: linear-gradient(to right, #0f2027, #203a43, #2c5364);
    color: white;
}

/* Make all input labels visible */
.stApp [data-testid="stWidgetLabel"] p {
    color: #FFFFFF !important;
    font-size: 16px !important;
    font-weight: 600 !important;
}

/* Input labels */
.stNumberInput label,
.stSelectbox label {
    color: #FFFFFF !important;
}

/* Input text */
.stNumberInput input,
.stSelectbox div {
    font-weight: 500 !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #17252a;
}

/* Sidebar text */
section[data-testid="stSidebar"] * {
    color: white;
}

/* Buttons */
.stButton > button {
    border-radius: 10px;
    font-weight: bold;
    padding: 10px 20px;
}

/* Main headings */
h1, h2, h3 {
    color: white;
}

</style>
""", unsafe_allow_html=True)


# ---------------- TOKEN ----------------
TOKEN = st.secrets["DATABRICKS_TOKEN"]

URL = "https://dbc-dbf5f17f-0276.cloud.databricks.com/serving-endpoints/foodbank-demand-api/invocations"


# ---------------- SESSION STATE ----------------
if "history" not in st.session_state:
    st.session_state.history = []

if "last_input" not in st.session_state:
    st.session_state.last_input = None

if "last_prediction" not in st.session_state:
    st.session_state.last_prediction = None


# ---------------- PREDICTION FUNCTION ----------------
def get_prediction(payload):

    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }

    response = requests.post(
        URL,
        headers=headers,
        json={"dataframe_records": [payload]},
        timeout=60
    )

    if response.status_code == 200:
        result = response.json()
        prediction = float(result["predictions"][0])
        return prediction

    raise Exception(
        f"API Error {response.status_code}: {response.text}"
    )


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

    st.write("""
    Welcome to FoodBank AI!

    An intelligent demand forecasting application
    designed to help food banks make better
    inventory and distribution decisions.
    """)

    st.markdown("### 🚀 What This Application Offers")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.info("📊 Demand Prediction")

    with col2:
        st.info("📈 Forecast Dashboard")

    with col3:
        st.info("📂 CSV Data Upload")


# ==================================================
# PREDICT
# ==================================================

elif menu == "📊 Predict":

    st.markdown("""
    <h2 style='text-align:center; color:#00f2fe;'>
    🚀 Intelligent Demand System
    </h2>
    """, unsafe_allow_html=True)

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

    # -------- MANUAL PREDICTION --------

    run_prediction = st.button(
        "🚀 Predict Demand",
        use_container_width=False
    )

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

        try:

            with st.spinner("🔮 AI analyzing demand..."):

                pred = get_prediction(payload)

            st.session_state.last_prediction = pred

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

            # -------- PREDICTION CARD --------

            st.markdown(
                f"""
                <div style="
                    background: linear-gradient(
                        135deg,
                        #1f4037,
                        #99f2c8
                    );
                    padding: 30px;
                    border-radius: 20px;
                    text-align: center;
                    color: #102820;
                    margin-top: 20px;
                    margin-bottom: 20px;
                ">

                    <h2 style="color:#102820;">
                        📦 Predicted Demand
                    </h2>

                    <h1 style="
                        font-size: 50px;
                        color: #102820;
                    ">
                        {pred:,.2f}
                    </h1>

                    <h3 style="color:{color};">
                        {level}
                    </h3>

                </div>
                """,
                unsafe_allow_html=True
            )

            # -------- DEMAND GRAPH --------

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
                    line=dict(
                        width=3,
                        color="#00f2fe"
                    ),
                    marker=dict(size=10)
                )
            )

            fig.update_layout(
                template="plotly_dark",
                title="Demand Forecast Analysis",
                paper_bgcolor="#203a43",
                plot_bgcolor="#203a43",
                font=dict(
                    color="white",
                    size=14
                ),
                xaxis_title="Demand Period",
                yaxis_title="Number of Items",
                height=450
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # -------- SAVE HISTORY --------

            st.session_state.history.append({
                "Month": month,
                "Day": day,
                "Previous Week": prev_week,
                "Rolling Average": avg,
                "Prediction": pred,
                "Demand Level": level
            })

        except Exception as e:

            st.error(f"Prediction failed: {str(e)}")


    # -------- SHOW LAST PREDICTION --------

    elif st.session_state.last_prediction is not None:

        st.info(
            f"Last prediction: "
            f"{st.session_state.last_prediction:,.2f} items"
        )


    # ==================================================
    # AUTO PREDICT - AT THE END
    # ==================================================

    st.markdown("---")

    auto_mode = st.checkbox(
        "⚡ Auto Predict (safe mode)"
    )

    if auto_mode:

        if st.session_state.last_input is not None:

            try:

                with st.spinner("⚡ Running automatic prediction..."):

                    pred = get_prediction(
                        st.session_state.last_input
                    )

                st.session_state.last_prediction = pred

                st.success(
                    f"⚡ Auto Prediction: {pred:,.2f} items"
                )

            except Exception as e:

                st.error(
                    f"Auto prediction failed: {str(e)}"
                )

        else:

            st.warning(
                "Please run a manual prediction first."
            )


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

        st.markdown("### 📈 Prediction Trend")

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=list(range(1, len(df) + 1)),
                y=df["Prediction"],
                mode="lines+markers",
                name="Predictions",
                line=dict(
                    color="#00f2fe",
                    width=3
                )
            )
        )

        fig.update_layout(
            template="plotly_dark",
            title="Demand Prediction History",
            paper_bgcolor="#203a43",
            plot_bgcolor="#203a43",
            font=dict(color="white"),
            xaxis_title="Prediction Number",
            yaxis_title="Predicted Demand",
            height=400
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.download_button(
            "⬇️ Download CSV",
            df.to_csv(index=False),
            "predictions.csv",
            "text/csv"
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
        "Upload your historical food bank demand dataset."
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
                df.head(20),
                use_container_width=True
            )

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Total Rows",
                    len(df)
                )

            with col2:
                st.metric(
                    "Total Columns",
                    len(df.columns)
                )

            st.subheader("Dataset Information")

            st.write(
                df.describe(include="all")
            )

        except Exception as e:

            st.error(
                f"Unable to read CSV: {str(e)}"
            )


# ==================================================
# ABOUT
# ==================================================

elif menu == "ℹ️ About":

    st.title("ℹ️ About FoodBank AI")

    st.markdown("""
    ### 🍽️ FoodBank Demand Forecasting System

    This application uses machine learning to predict
    food bank demand using historical demand patterns.

    ### 🧠 Technologies Used

    - Python
    - PySpark
    - Databricks
    - MLflow
    - Machine Learning
    - REST API
    - Streamlit
    - Plotly
    - Pandas

    ### 📊 Features Used for Prediction

    - Previous Week Items
    - Rolling Average
    - Average Household Size
    - Month
    - Day of Week
    - Lag 2
    - Lag 3

    ### 🎯 Project Objective

    To support food banks in demand planning,
    inventory management, and resource allocation
    through data-driven forecasting.
    """)
