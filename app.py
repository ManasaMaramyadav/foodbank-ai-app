import os
import requests
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

# 🔐 Load secrets from environment
DATABRICKS_URL = os.getenv("DATABRICKS_URL")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")

class InputData(BaseModel):
    prev_week_items: float
    rolling_avg_items: float
    avg_household_size: float
    month: int
    day_of_week: int
    lag_2: float
    lag_3: float

@app.get("/")
def home():
    return {"message": "FoodBank AI Backend Running"}

@app.post("/predict")
def predict(data: InputData):
    try:
        url = f"{DATABRICKS_URL}/serving-endpoints/foodbank-demand-api/invocations"

        headers = {
            "Authorization": f"Bearer {DATABRICKS_TOKEN}",
            "Content-Type": "application/json"
        }

        payload = {
            "inputs": [[
                data.prev_week_items,
                data.rolling_avg_items,
                data.avg_household_size,
                data.month,
                data.day_of_week,
                data.lag_2,
                data.lag_3
            ]]
        }

        response = requests.post(url, headers=headers, json=payload)

        return response.json()

    except Exception as e:
        return {"error": str(e)}
