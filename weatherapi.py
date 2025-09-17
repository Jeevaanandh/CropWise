import requests
from datetime import datetime, timedelta

# Your Weatherstack API key
API_KEY = "dc4bd920d31405be077d22434c625085"

# Latitude and longitude of the location
latitude = 40.7128   # Example: New York
longitude = -74.0060

# Get today's date and 6 months ago
end_date = datetime.today()
start_date = end_date - timedelta(days=180)

# Format dates as YYYY-MM-DD
start_date_str = start_date.strftime("%Y-%m-%d")
end_date_str = end_date.strftime("%Y-%m-%d")

# Weatherstack historical API endpoint
url = "http://api.weatherstack.com/historical"

# Request parameters
params = {
    "access_key": API_KEY,
    "query": f"{latitude},{longitude}",   # lat,long
    "historical_date_start": start_date_str,
    "historical_date_end": end_date_str,
    "hourly": "0"   # daily values only (no hourly breakdown)
}

# Make the request
response = requests.get(url, params=params)
data = response.json()

# Check for errors
if "error" in data:
    print("Error:", data["error"]["info"])
else:
    temps, hums, precs = [], [], []

    for date, values in data.get("historical", {}).items():
        temps.append(values["temperature"])
        hums.append(values["humidity"])
        precs.append(values["precip"])

    # Calculate averages
    avg_temp = sum(temps) / len(temps) if temps else None
    avg_hum = sum(hums) / len(hums) if hums else None
    avg_prec = sum(precs) / len(precs) if precs else None

    print(f"Average Temperature (°C): {avg_temp}")
    print(f"Average Humidity (%): {avg_hum}")
    print(f"Average Rainfall (mm): {avg_prec}")
