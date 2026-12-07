# Philippine Multi-City Weather ETL & Star Schema Pipeline

An automated end-to-end data engineering pipeline built in Python, SQLite, and GitHub Actions. It extracts live 7-day hourly weather forecasts for Guinobatan, Legazpi, and Manila from the Open-Meteo API, performs idempotent upserts, models a Star Schema, and runs automated data quality checks daily.

## Architecture & Pipeline Flow
1. **Multi-City Extract & Idempotent Load (pipeline.py):** Fetches hourly temperature and wind speed forecasts for 3 Philippine cities via REST API (
equests), cleans records with pandas, and executes INSERT OR REPLACE upserts into SQLite (weather.db) using a composite primary key (location_id, orecast_time).
2. **Star Schema Modeling (model_star_schema.py):** Transforms flat records into dim_locations and act_weather_hourly, and generates an analytics-ready daily comparison mart (mart_daily_weather).
3. **Automated Data Quality Checks (model_star_schema.py):** Asserts zero NULL values and verifies expected city counts on every run.
4. **Cloud Orchestration (.github/workflows/daily_etl.yml):** Scheduled via GitHub Actions to run automatically every day at 00:00 UTC (8:00 AM PHT).

## How to Run Locally
`ash
pip install requests pandas
python pipeline.py
python model_star_schema.py
`
