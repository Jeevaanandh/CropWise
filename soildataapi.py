import requests
import json

# API endpoint
url = "https://rest.isric.org/soilgrids/v2.0/properties/query"

# Query parameters
params = {
    "lon": 90,
    "lat": 28,
    "property": [
        "bdod", "cec", "cfvo", "clay", "nitrogen", "ocd", "ocs",
        "phh2o", "sand", "silt", "soc", "wv0010", "wv0033", "wv1500"
    ],
    "depth": [
        "0-5cm"
    ],
    "value": ["Q0.5", "Q0.05", "Q0.95", "mean", "uncertainty"]
}

# Make GET request
response = requests.get(url, params=params)

# Check response status
if response.status_code == 200:
    data = response.json()
    # Pretty-print JSON
    data2= data["properties"]["layers"]
    N=0
    pH=0
    for i in data2:
        if(i["name"]== "nitrogen"):
            N= i["unit_measure"]["d_factor"]

        if(i["name"]== "phh2o"):
            pH= i["unit_measure"]["d_factor"]
    print(N)
    print(pH)
else:
    print(f"Error {response.status_code}: {response.text}")
