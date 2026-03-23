from transform.accommodation import get_best_accommodation
from transform.costs import get_food_cost, get_local_transport_cost, parse_fare

_FLIGHT_PLACEHOLDER = {
    "price": 0,
    "travel_time_minutes": None,
    "departure_date": None,
    "legs": []
}


def transform(raw_data):
    processed = raw_data["processed_input"]
    transportation = raw_data["transportation_data"]
    accommodation_data = raw_data["accommodation_data"]
    weather_data = raw_data["weather_data"]
    misc_data = raw_data["misc_data"]
    travelers = processed["travelers"]
    flights = transportation["flights"]
    single_destination = len(processed["destinations"]) == 1

    itinerary = []

    # Outbound flight
    # For a single destination, flights is a single round-trip dict, not a list
    outbound = (flights if single_destination else flights[0]) or _FLIGHT_PLACEHOLDER
    itinerary.append(build_flight_transit(
        outbound,
        processed["departure_city"],
        processed["destinations"][0]["city"],
        travelers
    ))

    # Build destination + transit entries
    inter_transport = transportation["inter-destination-transport"]
    for i, destination in enumerate(processed["destinations"]):
        city = destination["city"]
        nights = destination["days"]

        accommodation = accommodation_data[i] if i < len(accommodation_data) else None
        best_accommodation = get_best_accommodation(accommodation, city, nights) if accommodation else None
        accommodation_cost = best_accommodation["total_cost_per_traveler"] if best_accommodation else 0

        weather = weather_data[i] if i < len(weather_data) else None

        misc = misc_data[i] if i < len(misc_data) else None
        food_cost_per_day = get_food_cost(misc) if misc else 0
        food_cost_total = round(food_cost_per_day * nights, 2)
        local_cost = get_local_transport_cost(misc, nights) if misc else 0
        estimated_cost = round(accommodation_cost + food_cost_total + local_cost, 2)

        itinerary.append({
            "type": "destination",
            "city": city,
            "country": destination["country"],
            "arrival_date": destination["arrival_date"],
            "departure_date": destination["departure_date"],
            "nights": nights,
            "travelers": travelers,
            "estimated_cost_per_traveler": estimated_cost,
            "cost_breakdown": {
                "accommodation": accommodation_cost,
                "food_and_drink": food_cost_total,
                "local_transport": local_cost
            },
            "weather": weather if weather else {},
            "accommodation": best_accommodation
        })

        # Add transit to next destination if not the last
        if i < len(processed["destinations"]) - 1:
            leg = inter_transport[i]
            from_city = processed["destinations"][i]["city"]
            to_city = processed["destinations"][i + 1]["city"]
            itinerary.append(build_transit_entry(leg, travelers, from_city, to_city))

    # Return flight
    # For single destination, round trip dict is reused for return, for multi-destination use flights[1]
    return_flight = (flights if single_destination else flights[1]) or _FLIGHT_PLACEHOLDER
    itinerary.append(build_flight_transit(
        return_flight,
        processed["destinations"][-1]["city"],
        processed["departure_city"],
        travelers
    ))

    # Trip summary totals
    destination_entries = [e for e in itinerary if e["type"] == "destination"]
    transit_entries = [e for e in itinerary if e["type"] == "transit"]

    total_accommodation = sum(e["cost_breakdown"]["accommodation"] for e in destination_entries)
    total_food = sum(e["cost_breakdown"]["food_and_drink"] for e in destination_entries)
    total_local = sum(e["cost_breakdown"]["local_transport"] for e in destination_entries)

    # For round trips, price covers both directions so only divide once
    if single_destination:
        total_flights = round((flights or _FLIGHT_PLACEHOLDER).get("price", 0) / travelers, 2)
    else:
        f0 = flights[0] or _FLIGHT_PLACEHOLDER
        f1 = flights[1] or _FLIGHT_PLACEHOLDER
        total_flights = round(
            (f0.get("price", 0) / travelers) +
            (f1.get("price", 0) / travelers), 2
        )

    # Exclude outbound/return flights from inter-destination transport total
    total_inter_transport = sum(
        e.get("price_per_traveler", 0) for e in transit_entries
        if not (e.get("from") == processed["departure_city"] or e.get("to") == processed["departure_city"])
    )

    total_cost = round(total_accommodation + total_food + total_local + total_flights + total_inter_transport, 2)

    trip_summary = {
        "destinations": [d["city"] for d in processed["destinations"]],
        "total_days": sum(d["days"] for d in processed["destinations"]),
        "travelers": travelers,
        "total_estimated_cost_per_traveler": total_cost,
        "totals_by_category": {
            "flights": total_flights,
            "inter_destination_transport": total_inter_transport,
            "accommodation": total_accommodation,
            "food_and_drink": total_food,
            "local_transport": total_local
        }
    }

    return {
        "trip_summary": trip_summary,
        "itinerary": itinerary
    }


def build_flight_transit(flight, from_city, to_city, travelers):
    return {
        "type": "transit",
        "mode": "flight",
        "from": from_city,
        "to": to_city,
        "price_per_traveler": round(flight.get("price", 0) / travelers, 2),
        "travel_time_minutes": flight.get("travel_time_minutes"),
        "departure_date": flight.get("departure_date"),
        "legs": flight.get("legs", [])
    }


def build_transit_entry(leg, travelers, from_city, to_city):
    if leg.get("mode") == "train":
        return {
            "type": "transit",
            "mode": "train",
            "from": leg.get("origin", "").split(",")[0].strip(),
            "to": leg.get("destination", "").split(",")[0].strip(),
            "price_per_traveler": parse_fare(leg.get("cheapest"), travelers),
            "travel_time_minutes": leg.get("travel_time_minutes"),
            "departure_date": leg.get("departure_date"),
            "fastest": leg.get("fastest"),
            "cheapest": leg.get("cheapest"),
            "daily_trains": leg.get("daily_trains"),
            "routes": leg.get("routes", [])
        }
    else:
        return build_flight_transit(leg, from_city, to_city, travelers)