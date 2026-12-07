import requests
import pandas as pd
import sqlite3
from datetime import datetime, timezone

# --- 1. EXTRACT: Pull live hourly weather data from a free API ---
print("1. Extracting data from Open-Meteo API...")
url = "https://api.open-meteo.com/v1/forecast"
params = {
    "latitude": 13.19,
    "longitude": 123.60,
    "hourly": "temperature_2m,wind_speed_10m"
}

response = requests.get(url, params=params)

response.raise_for_status()  # Stops the script if the website is down
raw_data = response.json()

# --- 2. TRANSFORM: Clean and format the messy JSON into a neat table ---
print("2. Transforming and cleaning data...")
hourly = raw_data["hourly"]

df = pd.DataFrame({
    "forecast_time": hourly["time"],
    "temperature_c": hourly["temperature_2m"],
    "wind_speed_kmh": hourly["wind_speed_10m"]
})

# Data Quality Check: Remove any rows where temperature is missing
df = df.dropna(subset=["temperature_c"])

# Add an audit column so we know exactly when our pipeline ran
df["extracted_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

print(f"Cleaned {len(df)} rows. Sample preview:")
print(df.head(3))

# --- 3. LOAD: Save the clean table into a real database file ---
print("3. Loading data into weather.db...")
conn = sqlite3.connect("weather.db")
df.to_sql("hourly_weather", conn, if_exists="replace", index=False)
conn.close()

print("SUCCESS! Pipeline finished and saved to weather.db.")
