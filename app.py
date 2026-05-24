from fastapi import FastAPI
from pydantic import BaseModel
import requests
import os

app = FastAPI(title="FoodBank Demand API")

# 🔐 Load from environment (GitHub / Render)
DATABRICKS_URL = os.getenv("DATABRICKS_URL")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")

# ---------------- INPUT MODEL ----------------
class InputData(BaseModel):
    prev_week_items: float
    rolling_avg_items: float
    avg_household_size: float
    month: int
    day_of_week: int
    lag_2: float
    lag_3: float

# ---------------- HOME ----------------
@app.get("/")
def home():
    return {"message": "FoodBank API Running 🚀"}

# ---------------- PREDICT ----------------
@app.post("/predict")
def predict(data: InputData):
    try:
        # 🔐 Headers
        headers = {
            "Authorization": f"Bearer {DATABRICKS_TOKEN}",
            "Content-Type": "application/json"
        }

        # 📦 Payload (Databricks format)
        payload = {
            "dataframe_records": [data.dict()]
        }

        # 📡 API Call
        response = requests.post(
            f"{DATABRICKS_URL}/serving-endpoints/foodbank-demand-api/invocations",
            headers=headers,
            json=payload
        )

        # ❌ Error handling
        if response.status_code != 200:
            return {"error": response.text}

        return response.json()

    except Exception as e:
        return {"error": str(e)}
