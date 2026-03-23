# Extract all misc costs, such as food, activities, travel insurance, tax multipliers, etc. --- IGNORE ---
import csv
import os
from models import Destination
import requests

_DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")


def get_misc_cost_data(processed_input):
    misc_cost_data = []
    for destination in processed_input["destinations"]:
        d = Destination(
            city=destination["city"],
            country=destination["country"],
            arrival_date=destination["arrival_date"],
            departure_date=destination["departure_date"],
            travelers=destination["travelers"]
        )
        inexpensive_meal_cost, meal_for_2_cost, mcdonalds_meal_cost = get_restaurants_cost_by_city(d.city, d.country)
        domestic_beer_cost_restaurant, imported_beer_cost_restaurant, domestic_beer_cost_market, imported_beer_cost_market = get_beer_cost_by_city(d.city, d.country)
        one_way_ticket_cost, monthly_pass_cost, gasoline_cost, taxi_cost = get_transport_cost_by_city(d.city, d.country)
        cappuccino_cost = get_cappuccino_cost_by_city(d.city, d.country)
        water_cost_market, water_cost_restaurant = get_water_cost_by_city(d.city, d.country)
        misc_cost_data.append({
            "city": d.city,
            "country": d.country,
            "arrival_date": d.arrival_date,
            "departure_date": d.departure_date,
            "travelers": d.travelers,
            "inexpensive_meal_cost": inexpensive_meal_cost,
            "meal_for_2_cost": meal_for_2_cost,
            "mcdonalds_meal_cost": mcdonalds_meal_cost,
            "domestic_beer_cost_restaurant": domestic_beer_cost_restaurant,
            "imported_beer_cost_restaurant": imported_beer_cost_restaurant,
            "domestic_beer_cost_market": domestic_beer_cost_market,
            "imported_beer_cost_market": imported_beer_cost_market,
            "one_way_ticket_cost": one_way_ticket_cost,
            "monthly_pass_cost": monthly_pass_cost,
            "gasoline_cost": gasoline_cost,
            "cappuccino_cost": cappuccino_cost,
            "taxi_cost_per_km": taxi_cost,
            "water_cost_market": water_cost_market,
            "water_cost_restaurant": water_cost_restaurant
        })
    return misc_cost_data


def get_restaurants_cost_by_city(city, country): # Returns costs in USD, will need to convert if currency is different
    with open(os.path.join(_DATA_DIR, "restaurants.csv"), newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            if row["city"] == city and row["country"] == country:
                try:
                    inexpensive_meal_cost = float(row["Meal, Inexpensive Restaurant"])
                    meal_for_2_cost = float(row["Meal for 2 People, Mid-range Restaurant, Three-course"])
                    mcdonalds_meal_cost = float(row["McMeal at McDonalds (or Equivalent Combo Meal)"])
                    return (inexpensive_meal_cost, meal_for_2_cost, mcdonalds_meal_cost)
                except ValueError:
                    return None, None, None
    return None, None, None


def get_beer_cost_by_city(city, country):
    with open(os.path.join(_DATA_DIR, "beer.csv"), newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            if row["city"] == city and row["country"] == country:
                try:
                    domestic_beer_cost_restaurant = float(row["Domestic Beer (0.5 liter draught) - Restaurant"])
                    imported_beer_cost_restaurant = float(row["Imported Beer (0.33 liter bottle) - Restaurant"])
                    domestic_beer_cost_market = float(row["Domestic Beer (0.5 liter bottle) - Market"])
                    imported_beer_cost_market = float(row["Imported Beer (0.33 liter bottle) - Market"])
                    return (domestic_beer_cost_restaurant, imported_beer_cost_restaurant, domestic_beer_cost_market, imported_beer_cost_market)
                except ValueError:
                    return None, None, None, None
    return None, None, None, None


def get_transport_cost_by_city(city, country):
    with open(os.path.join(_DATA_DIR, "transport.csv"), newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            if row["city"] == city and row["country"] == country:
                try:
                    one_way_ticket_cost = float(row["One-way Ticket (Local Transport)"])
                    monthly_pass_cost = float(row["Monthly Pass (Regular Price)"])
                    gasoline_cost = float(row["Gasoline (1 liter)"])
                    taxi_cost = float(row["Taxi 1km (Normal Tariff)"])
                    return one_way_ticket_cost, monthly_pass_cost, gasoline_cost, taxi_cost
                except ValueError:
                    return None, None, None, None
    return None, None, None, None


def get_cappuccino_cost_by_city(city, country):
    with open(os.path.join(_DATA_DIR, "cappuccino.csv"), newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            if row["city"] == city and row["country"] == country:
                try:
                    cappuccino_cost = float(row["Cappuccino (regular)"])
                    return cappuccino_cost
                except ValueError:
                    return None
    return None

def get_water_cost_by_city(city, country):
    with open(os.path.join(_DATA_DIR, "water.csv"), newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            if row["city"] == city and row["country"] == country:
                try:
                    water_cost_market = float(row["Water (1.5 liter bottle) - Market"])
                    water_cost_restaurant = float(row["Water (0.33 liter bottle) - Restaurant"])
                    return water_cost_market, water_cost_restaurant
                except ValueError:
                    return None, None
    return None, None


def get_country_info(country_name):
    try:
        response = requests.get(
            "https://api.vatcomply.com/countries",
            params={"search": country_name},
            timeout=10
        )
        response.raise_for_status()
        results = response.json()
        return results if results else None
    except requests.RequestException:
        return None
