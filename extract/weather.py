import openmeteo_requests
import requests_cache
import numpy as np
from retry_requests import retry
from requests import Session
from models import Destination
from extract.misc import get_country_info
from typing import cast

cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=cast(Session, retry_session)) # type: ignore

def get_weather_data(processed_input):
    weather_data = []
    for destination in processed_input["destinations"]:
        d = Destination(
            city=destination["city"],
            country=destination["country"],
            arrival_date=destination["arrival_date"],
            departure_date=destination["departure_date"],
            travelers=destination["travelers"]
        )
        info = get_country_info(d.country)
        if info:
            lat = info[0]["latitude"]
            lon = info[0]["longitude"]
        else:
            lat = None
            lon = None

        weather_info = get_weather_averages_by_location(lat, lon, d.arrival_date, d.departure_date)
        weather_data.append({
            "city": d.city,
            "country": d.country,
            "arrival_date": d.arrival_date,
            "departure_date": d.departure_date,
            **weather_info
        })
    return weather_data


def get_weather_averages_by_location(lat, lon, start_date, end_date):
    empty = {
        "avg_temp_c": None, 
        "avg_high_c": None, 
        "avg_low_c": None,
        "avg_precipitation_mm": None, 
        "avg_rain_mm": None,
        "avg_snowfall_cm": None, 
        "avg_wind_speed_kmh": None, 
        "avg_cloud_cover_pct": None
    }

    if lat is None or lon is None:
        return empty

    try:
        responses = openmeteo.weather_api(
            "https://climate-api.open-meteo.com/v1/climate",
            params={
                "latitude": lat,
                "longitude": lon,
                "start_date": start_date,
                "end_date": end_date,
                "models": ["CMCC_CM2_VHR4", "FGOALS_f3_H", "HiRAM_SIT_HR", "MRI_AGCM3_2_S", "EC_Earth3P_HR", "MPI_ESM1_2_XR", "NICAM16_8S"],
                "daily": [
                    "temperature_2m_max",
                    "temperature_2m_mean",
                    "temperature_2m_min",
                    "cloud_cover_mean",
                    "precipitation_sum",
                    "rain_sum",
                    "snowfall_sum",
                    "wind_speed_10m_max"
                ]
            }
        )

        # Each response is one model — collect values across all models then average
        all_models = {
            "temperature_2m_max": [],
            "temperature_2m_mean": [],
            "temperature_2m_min": [],
            "cloud_cover_mean": [],
            "precipitation_sum": [],
            "rain_sum": [],
            "snowfall_sum": [],
            "wind_speed_10m_max": []
        }

        for response in responses:
            daily = response.Daily()
            keys = list(all_models.keys())
            for i, key in enumerate(keys):
                variable = daily.Variables(i) # type: ignore
                if variable is None:
                    continue
                values = variable.ValuesAsNumpy()
                values = values[~np.isnan(values)]
                if len(values) > 0:
                    all_models[key].append(float(np.mean(values)))

        def cross_model_avg(key):
            values = all_models[key]
            return round(sum(values) / len(values), 1) if values else None

        return {
            "avg_temp_c": cross_model_avg("temperature_2m_mean"),
            "avg_high_c": cross_model_avg("temperature_2m_max"),
            "avg_low_c": cross_model_avg("temperature_2m_min"),
            "avg_precipitation_mm": cross_model_avg("precipitation_sum"),
            "avg_rain_mm": cross_model_avg("rain_sum"),
            "avg_snowfall_cm": cross_model_avg("snowfall_sum"),
            "avg_wind_speed_kmh": cross_model_avg("wind_speed_10m_max"),
            "avg_cloud_cover_pct": cross_model_avg("cloud_cover_mean")
        }

    except Exception as e:
        print(f"Error fetching weather data for {lat}, {lon}: {e}")
        return empty


    
if __name__ == "__main__":
    test_input = {
    "departure_city": "New York",
    "departure_country": "USA",
    "departure_airport": "JFK",
    "start_date": "2026-04-01",
    "end_date": "2026-04-15",
    "travelers": 2,
    "currency": "USD",
    "destinations": [
        {
            "city": "Paris",
            "country": "France",
            "days": 5,
            "arrival_date": "2026-04-01",
            "departure_date": "2026-04-06",
            "travelers": 2
        },
        {
            "city": "Rome",
            "country": "Italy",
            "days": 5,
            "arrival_date": "2026-04-06",
            "departure_date": "2026-04-11",
            "travelers": 2
        },
        {
            "city": "Barcelona",
            "country": "Spain",
            "days": 4,
            "arrival_date": "2026-04-11",
            "departure_date": "2026-04-15",
            "travelers": 2
        }
    ]
}


    result = get_weather_data(test_input)
    import json
    print(json.dumps(result, indent=4))
