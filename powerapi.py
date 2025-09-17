import requests
import pandas as pd
import math

# Location
latitude = 12.92
longitude = 79.13

# Date range (YYYYMMDD)
start_date = "20240701"
end_date   = "20241231"

# NASA POWER API endpoint
url = "https://power.larc.nasa.gov/api/temporal/daily/point"

# Parameters (added T2M and T2MDEW for RH calculation)
parameters = [
    "QV2M",          # Specific Humidity at 2m
    "T2M",           # Temperature at 2m
    "T2MDEW",        # Dew Point at 2m
    "T2M_MAX",       # Max Temperature
    "T2M_MIN",       # Min Temperature
    "PRECTOTCORR",   # Precipitation corrected
    "WS2M",          # Wind Speed
    "WD10M",         # Wind Direction
    "CLOUD_AMT",     # Cloud Amount
    "PS",            # Surface Pressure
    "GWETTOP"        # Top Soil Wetness
]

# Build query
params = {
    "parameters": ",".join(parameters),
    "start": start_date,
    "end": end_date,
    "latitude": latitude,
    "longitude": longitude,
    "format": "JSON",
    "community": "AG"
}

# Make request
response = requests.get(url, params=params)
data = response.json()

# Extract daily data
daily_data = data["properties"]["parameter"]

# ✅ Reformat into {date: {param: value}} structure
records = {}
for param, values in daily_data.items():
    for date, value in values.items():
        if date not in records:
            records[date] = {}
        records[date][param] = value

# Convert to DataFrame
df = pd.DataFrame.from_dict(records, orient="index")

# Convert index to datetime
df.index = pd.to_datetime(df.index)

# Convert to numeric
df = df.apply(pd.to_numeric, errors="coerce")

# --- Relative Humidity Calculation ---
def calc_rh(temp, dew):
    # Saturation vapor pressure (Tetens formula)
    e_t = 6.112 * math.exp((17.67 * temp) / (temp + 243.5))
    e_dew = 6.112 * math.exp((17.67 * dew) / (dew + 243.5))
    return (e_dew / e_t) * 100

df["RH"] = df.apply(lambda row: calc_rh(row["T2M"], row["T2MDEW"]), axis=1)

# --- Summary Stats ---
avg_qv2m = df["QV2M"].mean()
avg_tmax = df["T2M_MAX"].mean()

avg_rh   = df["RH"].mean()
total_precip = df["PRECTOTCORR"].sum()

print("✅ Weather summary for the date range:")
print(f"Average Specific Humidity (QV2M): {avg_qv2m:.2f}")
print(f"Average Max Temperature (T2M_MAX): {avg_tmax:.2f} °C")
print(f"Average Min Temperature (T2M_MIN): {avg_tmin:.2f} °C")
print(f"Average Relative Humidity (RH): {avg_rh:.2f} %")
print(f"Total Precipitation (PRECTOTCORR): {total_precip:.2f} mm")
