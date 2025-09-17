import requests
import math
import pandas as pd

# Define coordinates and time range (example: Jan–Jun 2024)
lat, lon = 12.97, 77.59  # Example: Bangalore
start_date = "20240101"
end_date = "20240630"

# NASA POWER API endpoint
url = (
    "https://power.larc.nasa.gov/api/temporal/daily/point"
    f"?parameters=T2M,T2MDEW"
    f"&community=AG"
    f"&longitude={lon}&latitude={lat}"
    f"&start={start_date}&end={end_date}"
    f"&format=JSON"
)

# Fetch data
response = requests.get(url)
data = response.json()

# Extract values
t2m = data["properties"]["parameter"]["T2M"]
t2mdew = data["properties"]["parameter"]["T2MDEW"]

# Function to calculate RH
def calc_rh(temp, dew):
    # Saturation vapor pressure (Tetens formula)
    e_t = 6.112 * math.exp((17.67 * temp) / (temp + 243.5))
    e_dew = 6.112 * math.exp((17.67 * dew) / (dew + 243.5))
    rh = (e_dew / e_t) * 100
    return rh

# Calculate RH for each day
rh_data = {date: calc_rh(t2m[date], t2mdew[date]) for date in t2m}

# Convert to DataFrame
df = pd.DataFrame({
    "T2M": t2m,
    "T2MDEW": t2mdew,
    "RH": rh_data
})

print(df.head())
