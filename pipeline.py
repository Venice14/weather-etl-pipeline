import requests
import pandas as pd
import sqlite3
from datetime import datetime, timezone

# 1. Define multiple cities to track
CITIES = [
    {"location_id": 1, "city_name": "Guinobatan", "region": "Albay", "lat": 13.19, "lon": 123.60},
    {"location_id": 2, "city_name": "Legazpi", "region": "Albay", "lat": 13.14, "lon": 123.73},
    {"location_id": 3, "city_name": "Manila", "region": "NCR", "lat": 14.60, "lon": 120.98},
]

url = "".join(["https:", "//", "api.", "open-meteo", ".com", "/v1/forecast"])
all_frames = []

# 2. EXTRACT & TRANSFORM: Loop through each city
print("1. Extracting live weather for 3 cities...")
for city in CITIES:
    params = {
        "latitude": city["lat"],
        "longitude": city["lon"],
        "hourly": "temperature_2m,wind_speed_10m"
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    hourly = response.json()["hourly"]

    df_city = pd.DataFrame({
        "location_id": city["location_id"],
        "city_name": city["city_name"],
        "region": city["region"],
        "latitude": city["lat"],
        "longitude": city["lon"],
        "forecast_time": hourly["time"],
        "temperature_c": hourly["temperature_2m"],
        "wind_speed_kmh": hourly["wind_speed_10m"]
    })
    all_frames.append(df_city)

# Combine all cities into one table and clean
df = pd.concat(all_frames, ignore_index=True)
df = df.dropna(subset=["temperature_c"])
df["extracted_at_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

# 3. INCREMENTAL LOAD (UPSERT): Insert or update without creating duplicates
print("2. Upserting records into weather.db...")
conn = sqlite3.connect("weather.db")
cursor = conn.cursor()

# Create table with a composite PRIMARY KEY (location_id + forecast_time)
cursor.execute("""
CREATE TABLE IF NOT EXISTS hourly_weather_v2 (
    location_id INTEGER,
    city_name TEXT,
    region TEXT,
    latitude REAL,
    longitude REAL,
    forecast_time TEXT,
    temperature_c REAL,
    wind_speed_kmh REAL,
    extracted_at_utc TEXT,
    PRIMARY KEY (location_id, forecast_time)
)
""")

# Insert new rows or replace existing ones if the timestamp already exists
upsert_sql = """
INSERT OR REPLACE INTO hourly_weather_v2 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
"""
cursor.executemany(upsert_sql, df.values.tolist())

total_rows = cursor.execute("SELECT COUNT(*) FROM hourly_weather_v2").fetchone()[0]
conn.commit()
conn.close()

print(f"SUCCESS! Processed {len(df)} rows. Total rows in database: {total_rows}")
