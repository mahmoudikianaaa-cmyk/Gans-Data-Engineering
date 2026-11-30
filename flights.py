import pandas as pd
import requests
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
from dotenv import dotenv_values
from db_connection import engine

config = dotenv_values(Path(__file__).parent / ".env")

api_key = config["AERODATABOX_API_KEY"]

airports_df = pd.read_sql(
    "SELECT airport_icao, airport_name, city_id FROM airports",
    engine
)

today = datetime.now(ZoneInfo("Europe/Berlin")).date()
tomorrow = today + timedelta(days=1)
following_day = tomorrow + timedelta(days=1)

flight_date = tomorrow.strftime("%Y-%m-%d")
next_date = following_day.strftime("%Y-%m-%d")

print("Flight collection date:", flight_date)

headers = {
    "X-RapidAPI-Key": api_key,
    "X-RapidAPI-Host": "aerodatabox.p.rapidapi.com"
}

params = {
    "direction": "Arrival",
    "withLeg": "true",
    "withCancelled": "false",
    "withCodeshared": "false",
    "withCargo": "false",
    "withPrivate": "false"
}

time_windows = [
    (f"{flight_date}T00:00", f"{flight_date}T12:00"),
    (f"{flight_date}T12:00", f"{next_date}T00:00")
]

flight_records = []

for airport_icao in airports_df["airport_icao"]:

    for start_time, end_time in time_windows:

        url = (
            "https://aerodatabox.p.rapidapi.com"
            f"/flights/airports/icao/{airport_icao}"
            f"/{start_time}/{end_time}"
        )

        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=30
        )

        print(airport_icao, start_time, response.status_code)

        if response.status_code != 200:
            raise RuntimeError("Flight API request failed")

        data = response.json()
        arrivals = data.get("arrivals", [])

        for flight in arrivals:

            flight_records.append({
                "flight_num": flight.get("number"),
                "departure_icao": flight.get(
                    "departure", {}
                ).get("airport", {}).get("icao"),
                "arrival_icao": airport_icao,
                "arrival_time": flight.get(
                    "arrival", {}
                ).get("scheduledTime", {}).get("local")
            })

flights_df = pd.DataFrame(
    flight_records,
    columns=[
        "flight_num",
        "departure_icao",
        "arrival_icao",
        "arrival_time"
    ]
)

flights_df["arrival_time"] = (
    pd.to_datetime(flights_df["arrival_time"], utc=True)
    .dt.tz_convert("Europe/Berlin")
    .dt.tz_localize(None)
)

print(flights_df.head())

print("Total flight records:", len(flights_df))

print("Flights per airport:")
print(flights_df["arrival_icao"].value_counts())

print("Missing values:")
print(flights_df.isna().sum())

print("Duplicate records:", flights_df.duplicated().sum())

existing_flights = pd.read_sql(
    """
    SELECT flight_num, departure_icao,
           arrival_icao, arrival_time
    FROM flights
    """,
    engine
)

print("Existing MySQL flights:", len(existing_flights))

new_flights = flights_df.merge(
    existing_flights,
    on=[
        "flight_num",
        "departure_icao",
        "arrival_icao",
        "arrival_time"
    ],
    how="left",
    indicator=True
)

new_flights = new_flights[
    new_flights["_merge"] == "left_only"
].drop(columns=["_merge"])

print("New flights to insert:", len(new_flights))

print("Flight dates:")
print(flights_df["arrival_time"].dt.date.value_counts())

print("New unmatched flight:")
print(new_flights.to_string(index=False))

unmatched_existing = existing_flights.merge(
    flights_df,
    on=[
        "flight_num",
        "departure_icao",
        "arrival_icao",
        "arrival_time"
    ],
    how="left",
    indicator=True
)

unmatched_existing = unmatched_existing[
    unmatched_existing["_merge"] == "left_only"
].drop(columns=["_merge"])

print("Unmatched existing flight:")
print(unmatched_existing.to_string(index=False))

from sqlalchemy import MetaData, Table
from sqlalchemy.dialects.mysql import insert

if flights_df.isna().any().any():
    raise ValueError("Missing flight information")

identity_df = flights_df.assign(
    flight_date=flights_df["arrival_time"].dt.date
)

if identity_df.duplicated([
    "flight_num",
    "departure_icao",
    "arrival_icao",
    "flight_date"
]).any():
    raise ValueError("Duplicate flight identities detected")

metadata = MetaData()

flights_table = Table(
    "flights",
    metadata,
    autoload_with=engine
)

records = flights_df.to_dict(orient="records")

if records:
    stmt = insert(flights_table).values(records)

    update_stmt = stmt.on_duplicate_key_update(
        arrival_time=stmt.inserted.arrival_time
    )

    with engine.begin() as connection:
        connection.execute(update_stmt)

    print("Flight data successfully saved to MySQL!")
else:
    print("No flight records received.")