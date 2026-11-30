import pandas as pd
import requests
from pathlib import Path
from dotenv import dotenv_values
from db_connection import engine

config = dotenv_values(Path(__file__).parent / ".env")

api_key = config["OPENWEATHER_API_KEY"]

cities_df = pd.read_sql(
    "SELECT city_id, city_name, latitude, longitude FROM cities",
    engine
)

print(cities_df)

weather_records = []

for _, city in cities_df.iterrows():

    url = "https://api.openweathermap.org/data/2.5/forecast"

    params = {
        "lat": city["latitude"],
        "lon": city["longitude"],
        "appid": api_key,
        "units": "metric"
    }

    response = requests.get(url, params=params, timeout=30)

    print(city["city_name"], response.status_code)

    if response.status_code != 200:
        raise RuntimeError("Weather API request failed")

    data = response.json()

    for forecast in data["list"]:

        weather_records.append({
            "city_id": city["city_id"],
            "forecast_time": forecast["dt_txt"],
            "temperature": forecast["main"]["temp"],
            "feels_like": forecast["main"]["feels_like"],
            "humidity": forecast["main"]["humidity"],
            "weather_condition": forecast["weather"][0]["main"],
            "weather_description": forecast["weather"][0]["description"],
            "wind_speed": forecast["wind"]["speed"],
            "rain_probability": forecast["pop"],
            "rain_volume": forecast.get("rain", {}).get("3h", 0)
        })

weather_df = pd.DataFrame(weather_records)

weather_df["forecast_time"] = (
    pd.to_datetime(weather_df["forecast_time"], utc=True)
    .dt.tz_convert("Europe/Berlin")
    .dt.tz_localize(None)
)

print(weather_df.head())
print("Total weather records:", len(weather_df))

print("Converted timestamps:")
print(weather_df[["city_id", "forecast_time"]].head())

existing_weather = pd.read_sql(
    "SELECT city_id, forecast_time FROM weather",
    engine
)

print("Existing weather records:", len(existing_weather))

new_weather = weather_df.merge(
    existing_weather,
    on=["city_id", "forecast_time"],
    how="left",
    indicator=True
)

new_weather = new_weather[
    new_weather["_merge"] == "left_only"
].drop(columns=["_merge"])

print("New weather records:", len(new_weather))

from sqlalchemy import MetaData, Table
from sqlalchemy.dialects.mysql import insert

metadata = MetaData()

weather_table = Table(
    "weather",
    metadata,
    autoload_with=engine
)

records = weather_df.to_dict(orient="records")

stmt = insert(weather_table).values(records)

update_stmt = stmt.on_duplicate_key_update(
    temperature=stmt.inserted.temperature,
    feels_like=stmt.inserted.feels_like,
    humidity=stmt.inserted.humidity,
    weather_condition=stmt.inserted.weather_condition,
    weather_description=stmt.inserted.weather_description,
    wind_speed=stmt.inserted.wind_speed,
    rain_probability=stmt.inserted.rain_probability,
    rain_volume=stmt.inserted.rain_volume
)

with engine.begin() as connection:
    connection.execute(update_stmt)

print("Weather data successfully saved to MySQL!")