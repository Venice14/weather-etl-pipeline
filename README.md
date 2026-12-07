# Guinobatan Weather Batch ETL & Star Schema Pipeline

An end-to-end local data engineering pipeline built in Python and SQLite. It extracts live 7-day hourly weather forecasts from the Open-Meteo API, cleans and validates the records, models them into a Star Schema, and generates an analytics-ready daily summary mart.

## Architecture & Pipeline Flow
1. **Extract (`pipeline.py`):** Fetches live hourly temperature and wind speed forecasts via REST API (`requests`).
2. **Transform & Load (`pipeline.py`):** Uses `pandas` to drop missing values, attach UTC extraction audit timestamps, and load raw records into SQLite (`weather.db`).
3. **Data Modeling (`model_star_schema.py`):** Transforms flat raw records into a Star Schema (`dim_locations` and `fact_weather_hourly`) and aggregates daily metrics into `mart_daily_weather`.
4. **Data Quality Testing (`model_star_schema.py`):** Runs automated assertions to verify zero `NULL` values exist in the final analytics mart.

## How to Run
```bash
pip install requests pandas
python pipeline.py
python model_star_schema.py
```
