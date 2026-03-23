"""
SCOPE:
A travel estimation tool that provides users with information on flight prices, exchange rates, and local weather conditions for their desired destinations. 
The tool will utilize APIs to gather real-time data and present it in a user-friendly format.
FUNCTIONALITY:
1. Flight Price Estimation: The tool will allow users to input their departure city, destination city, and travel dates. It will then use the SearchAPI to retrieve flight price estimates for the specified route and dates.
2. Exchange Rate Information: The tool will provide users with current exchange rates for the destination country, allowing them to understand the cost of their trip in their local currency.
3. Weather Forecast: The tool will offer a weather forecast for the destination city during the user's travel dates, helping them pack appropriately and plan their activities.
4. User Interface: The tool will have a simple command-line interface that prompts users for the necessary information and displays the results in a clear and organized manner.
5. Caching: To improve performance, the tool will implement caching for airport codes, reducing the number of API calls for frequently searched cities.
6. Error Handling: The tool will include error handling to manage issues such as invalid input, API errors, and network connectivity problems, providing users with informative messages to guide them in resolving these issues.
PIPELINE:
1. User Input: The user will provide their departure city, number of travelers, and start date for their trip, along with a list of destination cities, countries, and the number of days they plan to stay in each location.
2. Airport Code Retrieval: The tool will use the SearchAPI to retrieve the airport codes for the departure city and each destination city, utilizing caching to minimize API calls.
3. Extract layer will extract raw data from the APIs, including flight prices, train ticket prices, exchange rates, and weather forecasts. Use google routes API to check for transportation time and availability between destinations. 
4. Transform layer will process and format the extracted data, calculating total costs for flights and train tickets, converting prices to the user's local currency using exchange rates, and summarizing weather forecasts.
5. Load layer will present the processed information to the user in a clear and organized manner, including total estimated costs for flights and train tickets, exchange rate information, and weather forecasts for each destination.
Main.py will serve as the entry point for the application, orchestrating the flow of data through the extract, transform, and load layers, and handling user input and output. 
The utils.py file will contain helper functions for tasks such as date manipulation, airport code retrieval, and caching. 
The config.py file will manage API keys and other configuration settings for the application.
"""
from datetime import date, timedelta
from utils import get_airport_code
import re
from extract.transportation import get_transportation_data
from extract.accomodation import get_accommodation_data
from extract.weather import get_weather_data
from extract.misc import get_misc_cost_data
from transform.transform import transform
from load.display import display
import json


def main():
    while True:
        validated_input = validate_user_input()
        processed_input = process_user_input(validated_input)
        if double_check_input(processed_input):
            break

    # EXTRACT LAYER
    extracted_data = extract(processed_input)
    transportation_data, accommodation_data, weather_data, misc_data = extracted_data

    raw_data = {
        "processed_input": processed_input,
        "transportation_data": transportation_data,
        "accommodation_data": accommodation_data,
        "weather_data": weather_data,
        "misc_data": misc_data
    }

    # TRANSFORM LAYER
    transformed_data = transform(raw_data)

    # LOAD LAYER
    display(transformed_data)

    try:
        with open('output.json', 'w') as json_file:
            json.dump(transformed_data, json_file, indent=4)
        print("Data successfully saved to output.json")
    except IOError as e:
        print(f"An error occurred while writing the file: {e}")


##### INPUT LAYER #####

def validate_user_input():
    while True:
        try:
            departure_city = input("Enter your departure city (format: 'City, State' or 'City, Country'): ").strip()
            if not isinstance(departure_city, str) or "," not in departure_city:
                raise ValueError("Departure city must be a string in the format 'City, State' or 'City, Country'.")
            break
        except ValueError as e:
            print(f"Input validation error: {e}")
            continue
    while True:
        try:
            start_date = input("Enter your trip start date (format: YYYY-MM-DD): ").strip()
            if not re.match(r"\d{4}-\d{2}-\d{2}", start_date):
                raise ValueError("Start date must be in the format YYYY-MM-DD.")
            date.fromisoformat(start_date) # Validate date format
        except ValueError as e:
            print(f"Input validation error: {e}")
            continue
        break
    while True:
        try:
            travelers = int(input("Enter the number of travelers: ").strip())       
            if not isinstance(travelers, int) or travelers <= 0:
                raise ValueError("Number of travelers must be a positive integer.")
        except ValueError as e:
            print(f"Input validation error: {e}")
            continue
        break
    while True:
        try:
            currency = input("Enter your local currency (e.g., USD, EUR): ").strip().upper()
            if not currency or not isinstance(currency, str) or len(currency) != 3:
                raise ValueError("Currency must be a 3-letter string (e.g., USD, EUR).")
        except ValueError as e:
            print(f"Input validation error: {e}")
            continue
        break
    while True:
        try:         
            destinations = []
            while True:
                try:
                    city = input("Enter a destination city (format: 'City, Country') or 'Done' to finish: ").strip()
                    if city.lower() == "done":
                        break
                    if not isinstance(city, str) or "," not in city:
                        raise ValueError("Destination city must be a string in the format 'City, Country'.")
                    days = int(input(f"Enter the number of days you plan to stay in {city}: "))
                    if not isinstance(days, int) or days <= 0:
                        raise ValueError("Number of days must be a positive integer.")
                    destinations.append({"city": city, "days": days})
                except ValueError as e:
                    print(f"Input validation error: {e}")
                    continue

            if not isinstance(destinations, list) or len(destinations) == 0:
                raise ValueError("Destinations must be a non-empty list.")
                        
            for destination in destinations:
                city = destination.get("city")
                days = destination.get("days")
                if not city or not isinstance(city, str) or "," not in city:
                    raise ValueError("Each destination must have a city in the format 'City, Country'.")
                if not isinstance(days, int) or days <= 0:
                    raise ValueError("Each destination must have a positive integer for days of stay.")
                
        except ValueError as e:
            print(f"Input validation error: {e}")
            continue

        break
    return {
        "departure_city": departure_city,
        "start_date": start_date,
        "travelers": travelers,
        "currency": currency,
        "destinations": destinations
    }   

def process_user_input(validated_input):
    start_date = date.fromisoformat(validated_input["start_date"])
    trip_length = sum(destination["days"] for destination in validated_input["destinations"])
    end_date = start_date + timedelta(days=trip_length)

    city, country = validated_input["departure_city"].split(", ")

    for destination in validated_input["destinations"]:
        dest_city, dest_country = destination["city"].split(", ")
        destination["airport"] = get_airport_code(dest_city, dest_country)
    
    currency = validated_input["currency"]
    destinations = [
        {
            "city": destination["city"].split(", ")[0],
            "country": destination["city"].split(", ")[1],
            "airport": destination["airport"],
            "days": destination["days"],
            "arrival_date": (start_date + timedelta(days=sum(d["days"] for d in validated_input["destinations"][:i]))).isoformat(),
            "departure_date": (start_date + timedelta(days=sum(d["days"] for d in validated_input["destinations"][:i+1]))).isoformat(),
            "travelers": validated_input["travelers"]
        }
        for i, destination in enumerate(validated_input["destinations"])
    ]

    return {
        "departure_city": city,
        "departure_country": country,
        "departure_airport": get_airport_code(city, country),
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "travelers": validated_input["travelers"],
        "currency": currency,
        "destinations": destinations
    }

def double_check_input(processed_input):
    print("\nPlease review your trip details:")
    print(f"Departure: {processed_input['departure_city']}, {processed_input['departure_country']} (Airport: {processed_input['departure_airport']})")
    print(f"Travel Dates: {processed_input['start_date']} to {processed_input['end_date']}")
    print(f"Number of Travelers: {processed_input['travelers']}")
    print(f"Currency: {processed_input['currency']}")
    print("Destinations:")
    for dest in processed_input["destinations"]:
        print(f"  - {dest['city']}, {dest['country']} (Airport: {dest['airport']}), Stay: {dest['days']} days, Arrival: {dest['arrival_date']}, Departure: {dest['departure_date']}")
    
    while True:
        confirm = input("Is this information correct? (yes/no): ").strip().lower()
        if confirm in ["yes", "y"]:
            return True
        elif confirm in ["no", "n"]:
            print("Let's re-enter your trip details.")
            return False
        else:
            print("Please enter 'yes' or 'no'.")

            
##### EXTRACT LAYER #####
def extract(processed_input):
    transportation_data = get_transportation_data(processed_input)
    accommodation_data = get_accommodation_data(processed_input)
    weather_data = get_weather_data(processed_input)
    misc_data = get_misc_cost_data(processed_input)
    return transportation_data, accommodation_data, weather_data, misc_data

if __name__ == "__main__":
    main()