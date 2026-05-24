from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="FoodBank API")

DATABRICKS_URL = "https://dbc-dbf5f17f-0276.cloud.databricks.com/serving-endpoints/foodbank-demand-api/invocations"
TOKEN = os.getenv("DATABRICKS_TOKEN")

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
    return {"message": "FoodBank API Running"}

@app.post("/predict")
def predict(data: InputData):
    try:
        headers = {
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json"
        }

        payload = {
            "dataframe_records": [data.model_dump()]
        }

        response = requests.post(
            DATABRICKS_URL,
            headers=headers,
            json=payload
        )

        if response.status_code != 200:
            raise HTTPException(
                status_code=response.status_code,
                detail=response.text
            )

        return response.json()

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
