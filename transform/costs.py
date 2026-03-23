def get_food_cost(misc_data):
    mc_donalds_cost = misc_data.get("mcdonalds_meal_cost", 0) or 12
    low_end_cost = misc_data.get("inexpensive_meal_cost", 0) or 15
    mid_range_cost = misc_data.get("meal_for_2_cost", 0) or 25
    cappuccino_cost = misc_data.get("cappuccino_cost", 0) or 4.50

    daily_cost = mc_donalds_cost + low_end_cost + (mid_range_cost / 3) + (cappuccino_cost / 2)
    return round(daily_cost, 2)


def get_local_transport_cost(misc_data, nights, trips_per_day=4):
    if not misc_data:
        return 0
    ticket_cost = misc_data.get("one_way_ticket_cost", 0) or 2.50
    return round(ticket_cost * trips_per_day * nights, 2)


def parse_fare(fare_str, travelers):
    if not fare_str:
        return 0
    try:
        return round(float(fare_str.replace("$", "").strip()) / travelers, 2)
    except (ValueError, AttributeError):
        return 0