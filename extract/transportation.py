from datetime import datetime
from config import SERPAPI_KEY, GOOGLEAPI_KEY
from models import Destination
import requests
import serpapi
import json

client = serpapi.Client(api_key=SERPAPI_KEY)

#### TRANSPORTATION DATA EXTRACTION LAYER MAIN #####
def get_transportation_data(processed_input):
    trip_flights = get_trip_flights(processed_input) # flight data should be a list of dicts with transportation info for each flight, including departure and arrival airports, travel time, and cost.
    leg_transportation_data = get_leg_transportation_data(processed_input) # leg data should be a list of dicts with transportation info for each leg of the trip, including mode of transportation (flight
    transportation_data = {
        "flights": trip_flights,
        "inter-destination-transport": leg_transportation_data
    }
    return transportation_data


#### FLIGHT DATA EXTRACTION ####
def get_trip_flights(processed_input):
    if processed_input["destinations"][0]["airport"] == processed_input["destinations"][-1]["airport"]:
        return get_flights_round_trip(
            origin_airport=processed_input["departure_airport"],
            destination_airport=processed_input["destinations"][0]["airport"],
            departure_date=processed_input["start_date"],
            return_date=processed_input["end_date"],
            travelers=processed_input["travelers"]
        )
    else:
        arrival_flight = get_flights_one_way(
            origin_airport=processed_input["departure_airport"],
            destination_airport=processed_input["destinations"][0]["airport"],
            departure_date=processed_input["start_date"],
            travelers=processed_input["travelers"]
        )
        departure_flight = get_flights_one_way(
            origin_airport=processed_input["destinations"][-1]["airport"],
            destination_airport=processed_input["departure_airport"],
            departure_date=processed_input["end_date"],
            travelers=processed_input["travelers"]
        )
        return [arrival_flight, departure_flight]


def get_flights_round_trip(origin_airport, destination_airport, departure_date, return_date, travelers):
    try:
        results = client.search({
            "engine": "google_flights",
            "departure_id": origin_airport,
            "arrival_id": destination_airport,
            "outbound_date": departure_date,
            "return_date": return_date,
            "type": "1",
            "sort_by": "1",
            "adults": travelers
            })
            
        best_flights = results.get("best_flights", [])

        flights = []

        for flight in best_flights:
            legs = flight.get("flights", [])
            flight_info = {
                "origin_airport": origin_airport,
                "destination_airport": destination_airport,
                "departure_date": departure_date,
                "return_date": return_date,
                "travelers": travelers,
                "price": flight.get("price"),
                "type": flight.get("type"),
                "travel_time_minutes": flight.get("total_duration"),
                "legs": [
                    {
                        "origin_airport": leg.get("departure_airport", {}).get("id"),
                        "destination_airport": leg.get("arrival_airport", {}).get("id"),
                        "departure_time": leg.get("departure_airport", {}).get("time"),
                        "arrival_time": leg.get("arrival_airport", {}).get("time"),
                        "duration": leg.get("duration"),
                        "layover_minutes": (
                            int((
                                datetime.strptime(legs[j+1].get("departure_airport", {}).get("time"), "%Y-%m-%d %H:%M") -
                                datetime.strptime(leg.get("arrival_airport", {}).get("time"), "%Y-%m-%d %H:%M")
                            ).total_seconds() // 60)
                            if j < len(legs) - 1 else None
                        ),
                        "airline": leg.get("airline"),
                        "flight_number": leg.get("flight_number")
                    }
                    for j, leg in enumerate(legs)
                ]            
            }

            flights.append(flight_info)

        return flights[0] if flights else None
    
    except Exception as e:
        print(f"Error fetching round-trip flight data for {origin_airport} to {destination_airport} on {departure_date} and return on {return_date}: {e}")
        return None


def get_flights_one_way(origin_airport, destination_airport, departure_date, travelers): 
    try:
        results = client.search({
            "engine": "google_flights",
            "departure_id": origin_airport,
            "arrival_id": destination_airport,
            "outbound_date": departure_date,
            "type": "2",
            "sort_by": "1",
            "adults": travelers
            })
            
        best_flights = results.get("best_flights", [])

        flights = []

        for flight in best_flights:
            legs = flight.get("flights", [])
            flight_info = {
                "origin_airport": origin_airport,
                "destination_airport": destination_airport,
                "departure_date": departure_date,
                "travelers": travelers,
                "price": flight.get("price"),
                "price_per_person": round((flight.get("price") or 0) / travelers, 2),
                "type": flight.get("type"),
                "travel_time_minutes": flight.get("total_duration"),
                "mode": "flight",
                "legs": [
                    {
                        "origin_airport": leg.get("departure_airport", {}).get("id"),
                        "destination_airport": leg.get("arrival_airport", {}).get("id"),
                        "departure_time": leg.get("departure_airport", {}).get("time"),
                        "arrival_time": leg.get("arrival_airport", {}).get("time"),
                        "travel_time_minutes": leg.get("duration"),
                        "layover_minutes": (
                            int((
                                datetime.strptime(legs[j+1].get("departure_airport", {}).get("time"), "%Y-%m-%d %H:%M") -
                                datetime.strptime(leg.get("arrival_airport", {}).get("time"), "%Y-%m-%d %H:%M")
                            ).total_seconds() // 60)
                            if j < len(legs) - 1 else None
                        ),
                        "airline": leg.get("airline"),
                        "flight_number": leg.get("flight_number")
                    }
                    for j, leg in enumerate(legs)
                ]
            }

            flights.append(flight_info)

        return flights[0] if flights else None
    
    except Exception as e:
        print(f"Error fetching flight data for {origin_airport} to {destination_airport} on {departure_date}: {e}")
        return None


#### LEG DATA EXTRACTION ####
def get_leg_transportation_data(processed_input):
    leg_transportation_data = []
    for i in range(len(processed_input["destinations"]) - 1):
        origin = processed_input["destinations"][i]["city"] + ", " + processed_input["destinations"][i]["country"]
        destination = processed_input["destinations"][i+1]["city"] + ", " + processed_input["destinations"][i+1]["country"]
        departure_date = processed_input["destinations"][i]["departure_date"]

        transit_data = get_transit_data(origin, destination)
        fastest_available_transit_time = transit_data["travel_time_minutes"] if transit_data else 0

        if transit_data is not None and fastest_available_transit_time <= 800:  # If the fastest transit option is 13 hours or less, default to train, else default to flight
            leg_transportation_data.append({
                "origin": origin,
                "destination": destination,
                "departure_date": departure_date,
                "travel_time_minutes": fastest_available_transit_time,
                "mode": "train",
                "cheapest": transit_data["cheapest"],
                "fastest": transit_data["fastest"],
                "daily_trains": transit_data["daily_trains"],
                "routes": transit_data["routes"]
            })
        else:
            flight = get_flights_one_way(
                origin_airport=processed_input["destinations"][i]["airport"],
                destination_airport=processed_input["destinations"][i+1]["airport"],
                departure_date=departure_date,
                travelers=processed_input["travelers"]
            )
            if flight:
                leg_transportation_data.append(flight)
            else:
                leg_transportation_data.append({
                    "origin": origin,
                    "destination": destination,
                    "departure_date": departure_date,
                    "error": "No transportation data available"
                })

    return leg_transportation_data


def get_transit_data(pointA, pointB):
    try:
        response = requests.get(
            "https://serpapi.com/search",
            params={
                "engine": "google",
                "q": f"train from {pointA} to {pointB}",
                "api_key": SERPAPI_KEY
            }
        )
        data = response.json()

        answer_box = data.get("answer_box", {})
        if answer_box.get("type") != "transport_options":
            return None

        routes = answer_box.get("routes", [])
        priced_routes = [r for r in routes if "fare" in r]

        if not priced_routes:
            return None
                
        fastest = answer_box.get("fastest", "0h")
        hours = int(fastest.split("h")[0]) if "h" in fastest else 0
        minutes = int(fastest.split("h")[-1].replace("m", "").strip()) if "m" in fastest else 0
        travel_time_minutes = hours * 60 + minutes

        return {
            "origin": answer_box.get("from"),
            "destination": answer_box.get("to"),
            "cheapest": answer_box.get("cheapest"),
            "fastest": answer_box.get("fastest"),
            "travel_time_minutes": travel_time_minutes,
            "daily_trains": answer_box.get("daily_trains"),
            "routes": [
                {
                    "duration": r.get("duration"),
                    "fare": r.get("fare"),
                    "changes": r.get("changes"),
                    "fast": r.get("fast", False)
                }
                for r in priced_routes
            ]
        }

    except requests.RequestException as e:
        print(f"Error fetching transit data for {pointA} to {pointB}: {e}")
        return None
