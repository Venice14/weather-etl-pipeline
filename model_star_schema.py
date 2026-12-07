import sqlite3

conn = sqlite3.connect("weather.db")
cursor = conn.cursor()

print("1. Building Multi-City Star Schema...")
cursor.executescript("""
-- Dimension Table: Dynamically populated from unique cities
DROP TABLE IF EXISTS dim_locations;
CREATE TABLE dim_locations AS
SELECT DISTINCT
    location_id,
    city_name,
    region,
    latitude,
    longitude
FROM hourly_weather_v2;

-- Fact Table: Hourly measurements for all cities
DROP TABLE IF EXISTS fact_weather_hourly;
CREATE TABLE fact_weather_hourly AS
SELECT 
    location_id,
    DATE(forecast_time) AS forecast_date,
    forecast_time,
    temperature_c,
    wind_speed_kmh,
    extracted_at_utc
FROM hourly_weather_v2;

-- Analytics Mart: Daily summary per city
DROP TABLE IF EXISTS mart_daily_weather;
CREATE TABLE mart_daily_weather AS
SELECT 
    l.city_name,
    f.forecast_date,
    ROUND(MIN(f.temperature_c), 1) AS min_temp_c,
    ROUND(MAX(f.temperature_c), 1) AS max_temp_c,
    ROUND(AVG(f.temperature_c), 1) AS avg_temp_c,
    ROUND(MAX(f.wind_speed_kmh), 1) AS max_wind_kmh
FROM fact_weather_hourly f
JOIN dim_locations l 
    ON f.location_id = l.location_id
GROUP BY l.city_name, f.forecast_date
ORDER BY f.forecast_date ASC, l.city_name ASC;
""")

# 2. Data Quality Tests
print("2. Running Data Quality tests...")
null_count = cursor.execute("""
    SELECT COUNT(*) FROM mart_daily_weather 
    WHERE forecast_date IS NULL OR avg_temp_c IS NULL
""").fetchone()[0]
assert null_count == 0, "TEST FAILED: Found NULL values!"

city_count = cursor.execute("SELECT COUNT(*) FROM dim_locations").fetchone()[0]
assert city_count == 3, f"TEST FAILED: Expected 3 cities, found {city_count}!"
print(f"   -> PASSED: Zero NULLs and all {city_count} cities verified.")

# 3. Preview Today's Forecast Across All 3 Cities
print("\n--- TODAY'S FORECAST COMPARISON ---")
rows = cursor.execute("SELECT * FROM mart_daily_weather LIMIT 3").fetchall()
for row in rows:
    print(row)

conn.commit()
conn.close()
