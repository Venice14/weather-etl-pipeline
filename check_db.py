import sqlite3

conn = sqlite3.connect("weather.db")
cursor = conn.cursor()

# Count total rows saved in the table
total = cursor.execute("SELECT COUNT(*) FROM hourly_weather").fetchone()[0]
print(f"Total rows in weather.db: {total}")

# Find the hottest predicted temperature
hottest = cursor.execute("""
    SELECT forecast_time, temperature_c 
    FROM hourly_weather 
    ORDER BY temperature_c DESC 
    LIMIT 1
""").fetchone()
print(f"Hottest forecast hour: {hottest[0]} at {hottest[1]}°C")

conn.close()
