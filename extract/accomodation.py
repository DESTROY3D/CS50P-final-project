# Use serpapi to get hostel and hotel data for each destination, including price, location, and amenities.
import serpapi
from datetime import date, timedelta    
from config import SERPAPI_KEY
from models import Destination

client = serpapi.Client(api_key=SERPAPI_KEY)

#### ACCOMMODATION DATA EXTRACTION LAYER MAIN #####
def get_accommodation_data(processed_input):
    accommodation_data = []

    for destination in processed_input["destinations"]:
        destination = Destination(
            city=destination["city"],
            country=destination["country"],
            arrival_date=destination["arrival_date"],
            departure_date=destination["departure_date"],
            travelers=destination["travelers"]
        )
        accommodation_info = get_accommodation_info_hostels(destination.city, destination.country, destination.arrival_date, destination.departure_date, destination.travelers)
        # Planning to get hotels and airbnb data too, but want to limit API calls.

        if accommodation_info:
            accommodation_data.append({
                "city": destination.city,
                "country": destination.country,
                "arrival_date": destination.arrival_date,
                "departure_date": destination.departure_date,
                "travelers": destination.travelers,
                "accommodation_info": accommodation_info
            })
        else:
            accommodation_data.append({
                "city": destination.city,
                "country": destination.country,
                "arrival_date": destination.arrival_date,
                "departure_date": destination.departure_date,
                "travelers": destination.travelers,
                "accommodation_info": None
            })
    return accommodation_data


def get_accommodation_info_hostels(city, country, arrival_date, departure_date, travelers):
    try:
        raw_results = client.search({
            "engine": "google_hotels",
            "q": f"hostel dorms in {city}, {country}",
            "check_in_date": arrival_date,
            "check_out_date": departure_date,
            "property_types": "14",
            "adults": str(travelers),
            "min_price": "1"
        })

        properties = raw_results.get("properties", [])
        hostels = []

        for property in properties:
            hostel = {
                "name": property.get("name"),
                "description": property.get("description"),
                "price_per_night": property.get("rate_per_night", {}).get("extracted_lowest"),
                "overall_rating": property.get("overall_rating"),
                "location_rating": property.get("location_rating"),
                "review_count": property.get("reviews"),
                "hotel_class": property.get("extracted_hotel_class"),
                "check_in_time": property.get("check_in_time"),
                "check_out_time": property.get("check_out_time"),
                "amenities": property.get("amenities", []),
                "coordinates": property.get("gps_coordinates"),
                "link": property.get("link"),
                "property_token": property.get("property_token"),
                "thumbnail": (property.get("images") or [{}])[0].get("thumbnail"),
                "reviews_breakdown": [
                    {
                        "category": r.get("name"),
                        "positive": r.get("positive"),
                        "negative": r.get("negative"),
                        "neutral": r.get("neutral"),
                        "total": r.get("total_mentioned")
                    }
                    for r in property.get("reviews_breakdown", [])
                ]
            }
            hostels.append(hostel)

        return hostels



    except Exception as e:
        print(f"Error fetching hostel accommodation data for {city}, {country}: {e}")
        return None