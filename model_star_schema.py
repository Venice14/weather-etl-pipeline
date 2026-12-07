import sqlite3

conn = sqlite3.connect("weather.db")
cursor = conn.cursor()

print("1. Building Star Schema (Dimension & Fact tables)...")
cursor.executescript("""
-- Create Dimension Table for Locations
DROP TABLE IF EXISTS dim_locations;
CREATE TABLE dim_locations (
    location_id INTEGER PRIMARY KEY,
    city_name TEXT,
    region TEXT,
    latitude REAL,
    longitude REAL
);

INSERT INTO dim_locations VALUES 
    (1, 'Guinobatan', 'Albay', 13.19, 123.60);

-- Create Fact Table linking measurements to location_id
DROP TABLE IF EXISTS fact_weather_hourly;
CREATE TABLE fact_weather_hourly AS
SELECT 
    1 AS location_id,
    DATE(forecast_time) AS forecast_date,
    forecast_time,
    temperature_c,
    wind_speed_kmh,
    extracted_at_utc
FROM hourly_weather;

-- Build Analytics Mart: Daily Summary for Analysts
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
ORDER BY f.forecast_date ASC;
""")

# 2. Run Data Quality Tests (just like dbt!)
print("2. Running automated Data Quality tests...")
null_count = cursor.execute("""
    SELECT COUNT(*) FROM mart_daily_weather 
    WHERE forecast_date IS NULL OR avg_temp_c IS NULL
""").fetchone()[0]

assert null_count == 0, "TEST FAILED: Found NULL values in mart_daily_weather!"
print("   -> PASSED: Zero NULL values found.")

# 3. Preview the final Analytics Mart
print("\n--- DAILY WEATHER SUMMARY (ANALYTICS MART) ---")
rows = cursor.execute("SELECT * FROM mart_daily_weather").fetchall()
for row in rows:
    print(row)

conn.commit()
conn.close()
