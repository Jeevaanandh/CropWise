from fastapi import FastAPI
import pandas as pd
import requests
import json
import math
from pydantic import BaseModel
import tensorflow as tf
import numpy as np

from fastapi.middleware.cors import CORSMiddleware

app= FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # for dev, allow all. Later restrict to your app’s domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import requests

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Helper function to fetch soil data
def fetch_soil_data(lat: float, lon: float):
    url = "https://rest.isric.org/soilgrids/v2.0/properties/query"
    params = {
        "lon": lon,
        "lat": lat,
        "property": [
            "nitrogen", "ocd", "ocs",
            "phh2o", "sand", "silt", "soc", "wv0010", "wv0033", "wv1500"
        ],
        "depth": ["0-5cm"],
        "value": ["Q0.5", "Q0.05", "Q0.95", "mean", "uncertainty"]
    }

    response = requests.get(url, params=params)
    if response.status_code == 200:
        data = response.json()
        layers = data.get("properties", {}).get("layers", [])
        
        result = {}
        for layer in layers:
            name = layer.get("name")
            d_factor = layer.get("unit_measure", {}).get("d_factor")
            if name in ["nitrogen", "phh2o"]:
                result[name] = d_factor

        return {"success": True, "data": result}
    else:
        return {"success": False, "error": f"{response.status_code}: {response.text}"}


# FastAPI route
@app.get("/soil")
def soil_endpoint(lat: float, lon: float):
    return fetch_soil_data(lat, lon)

    






@app.get("/weather/{city}")
def get_weather(city: str):
    url = "http://api.weatherstack.com/current"
    params = {
        "access_key": "dc4bd920d31405be077d22434c625085",
        "query": city
    }
    response = requests.get(url, params=params)
    return response.json()





def calc_rh(temp, dew):
    e_t = 6.112 * math.exp((17.67 * temp) / (temp + 243.5))
    e_dew = 6.112 * math.exp((17.67 * dew) / (dew + 243.5))
    return (e_dew / e_t) * 100

# API endpoint
@app.get("/historic")
def historic_weather(lat: float, lon: float, start_date: str = "20240701", end_date: str = "20241231"):
    try:
        url = "https://power.larc.nasa.gov/api/temporal/daily/point"
        parameters = [
            "QV2M", "T2M", "T2MDEW", "T2M_MAX", "T2M_MIN",
            "PRECTOTCORR", "WS2M", "WD10M", "CLOUD_AMT", "PS", "GWETTOP"
        ]
        params = {
            "parameters": ",".join(parameters),
            "start": start_date,
            "end": end_date,
            "latitude": lat,
            "longitude": lon,
            "format": "JSON",
            "community": "AG"
        }

        response = requests.get(url, params=params)
        data = response.json()
        daily_data = data["properties"]["parameter"]

        # Reformat into {date: {param: value}}
        records = {}
        for param, values in daily_data.items():
            for date, value in values.items():
                if date not in records:
                    records[date] = {}
                records[date][param] = value

        # Convert to DataFrame
        df = pd.DataFrame.from_dict(records, orient="index")
        df.index = pd.to_datetime(df.index)
        df = df.apply(pd.to_numeric, errors="coerce")

        # Calculate Relative Humidity
        df["RH"] = df.apply(lambda row: calc_rh(row["T2M"], row["T2MDEW"]), axis=1)

        # Summary statistics
        summary = {
            "QV2M": round(df["QV2M"].mean(), 2),
            "T2M_MAX": round(df["T2M_MAX"].mean(), 2),
            "RH": round(df["RH"].mean(), 2),
            "PRECTOTCORR": round(df["PRECTOTCORR"].sum(), 2)
        }

        return {"success": True, "data": summary}

    except Exception as e:
        return {"success": False, "error": str(e)}





  

  




model = tf.keras.models.load_model("crop_recommendation_model.h5")

# Request schema
class CropRequest(BaseModel):
    nitrogen: float
    ph: float
    temperature: float
    precipitation: float
    humidity: float

# Response schema
class CropResponse(BaseModel):
    crop: str
    confidence: float

# Define label mapping (update to match your training classes)
CROP_LABELS = ["Rice", "Maize", "Soyabeans", "beans", "peas", "groundnuts", "cowpeas", "banana", "mango", "grapes", "watermelon", "apple", "orange", "Cotton", "coffee"]

# FastAPI app


@app.post("/predict", response_model=CropResponse)
def predict(request: CropRequest):
    # Prepare input for model
    input_data = np.array([[ 
        request.nitrogen,
        request.ph,
        request.temperature,
        request.precipitation,
        request.humidity
    ]])

    # Run prediction
    prediction = model.predict(input_data)
    predicted_index = np.argmax(prediction)
    crop = CROP_LABELS[predicted_index]
    confidence = float(np.max(prediction))

    return {"crop": crop, "confidence": confidence}