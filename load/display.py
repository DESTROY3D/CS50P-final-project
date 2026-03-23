def format_duration(minutes):
    if not minutes:
        return "N/A"
    hours = minutes // 60
    mins = minutes % 60
    if hours and mins:
        return f"{hours}h {mins}m"
    elif hours:
        return f"{hours}h"
    else:
        return f"{mins}m"


def display(transformed_data):
    trip_summary = transformed_data["trip_summary"]
    itinerary = transformed_data["itinerary"]

    display_trip_summary(trip_summary)

    for entry in itinerary:
        if entry["type"] == "transit":
            display_transit(entry)
        elif entry["type"] == "destination":
            display_destination(entry)


def display_trip_summary(summary):
    print("\n" + "=" * 60)
    print("  TRIP SUMMARY")
    print("=" * 60)
    print(f"  Destinations : {' → '.join([d.title() for d in summary['destinations']])}")
    print(f"  Total Days   : {str(summary['total_days']).title()}")
    print(f"  Travelers    : {str(summary['travelers']).title()}")
    print(f"  Est. Cost    : ${summary['total_estimated_cost_per_traveler']:,.2f} per person")
    print("-" * 60)
    print("  COST BREAKDOWN (per person)")
    print("-" * 60)
    totals = summary["totals_by_category"]
    categories = {
        "flights": f"Flights ({summary.get('departure_city', 'Home').title()} in/out)",
        "inter_destination_transport": "Inter-destination Transport",
        "accommodation": "Accommodation",
        "food_and_drink": "Food & Drink",
        "local_transport": "Local Transport"
    }
    for key, label in categories.items():
        print(f"  {label:<30} ${totals.get(key, 0):>8,.2f}")
    print("=" * 60)


def display_transit(transit):
    mode = transit["mode"].upper()
    from_city = transit["from"]
    to_city = transit["to"]
    print(f"\n  ✈  " if transit["mode"] == "flight" else f"\n  🚆  ", end="")
    print(f"[{mode}] {from_city} → {to_city}".title())
    print("  " + "-" * 40)
    print(f"  {'Date':<20} {transit.get('departure_date', 'N/A')}")
    print(f"  {'Duration':<20} {format_duration(transit.get('travel_time_minutes'))}")
    print(f"  {'Price (per person)':<20} ${transit.get('price_per_traveler', 0):,.2f}")

    if transit["mode"] == "flight" and transit.get("legs"):
        print(f"  {'Legs':<20}")
        for leg in transit["legs"]:
            layover = f" | Layover: {format_duration(leg['layover_minutes'])}" if leg.get("layover_minutes") else ""
            print(f"    {leg['origin_airport']} → {leg['destination_airport']}  {leg['departure_time']} - {leg['arrival_time']}  ({leg['airline']} {leg['flight_number']}){layover}")

    if transit["mode"] == "train" and transit.get("routes"):
        print(f"  {'Cheapest Route':<20} {transit.get('cheapest')} ({transit.get('fastest')} fastest)")
        print(f"  {'Daily Trains':<20} {transit.get('daily_trains')}")


def display_destination(dest):
    print("\n" + "=" * 60)
    print(f"  {dest['city'].upper()}, {dest['country'].upper()}")
    print("=" * 60)
    print(f"  {'Dates':<20} {dest['arrival_date']} → {dest['departure_date']} ({dest['nights']} nights)")
    print(f"  {'Est. Cost':<20} ${dest['estimated_cost_per_traveler']:,.2f} per person")

    # Cost breakdown
    print("\n  COSTS (per person)")
    print("  " + "-" * 40)
    breakdown = dest["cost_breakdown"]
    labels = {
        "accommodation": "Accommodation",
        "food_and_drink": "Food & Drink",
        "local_transport": "Local Transport"
    }
    for key, label in labels.items():
        print(f"  {label:<20} ${breakdown.get(key, 0):>8,.2f}")

    # Weather
    w = dest.get("weather", {})
    if w:
        print("\n  WEATHER")
        print("  " + "-" * 40)
        print(f"  {'Avg Temp':<20} {w.get('avg_temp_c')}°C  (High: {w.get('avg_high_c')}°C  Low: {w.get('avg_low_c')}°C)")
        print(f"  {'Wind':<20} {w.get('avg_wind_speed_kmh')} km/h")
        print(f"  {'Cloud Cover':<20} {w.get('avg_cloud_cover_pct')}%")
        print(f"  {'Precipitation':<20} {w.get('avg_precipitation_mm')} mm/day")

    # Accommodation
    acc = dest.get("accommodation", {})
    if acc:
        print("\n  ACCOMMODATION")
        print("  " + "-" * 40)
        print(f"  {acc['name']}")
        if acc.get("description"):
            print(f"  {acc['description']}")
        print(f"  {'Rating':<20} {acc.get('overall_rating')} / 5.0  ({acc.get('review_count')} reviews)")
        print(f"  {'Location Rating':<20} {acc.get('location_rating')} / 5.0")
        if acc.get("reviews_breakdown"):
            for review in acc["reviews_breakdown"]:
                positive = review.get("positive", 0)
                total = review.get("total", 0)
                score = f"{round((positive / total) * 100)}% positive" if total > 0 else "N/A"
                print(f"    {review['category']:<18} {score}  ({total} reviews)")
        print(f"  {'Price':<20} ${acc.get('price_per_night')}/night")
        print(f"  {'Total':<20} ${acc.get('total_cost_per_traveler')} per person for {dest['nights']} nights")
        if acc.get("check_in_time"):
            print(f"  {'Check-in':<20} {acc.get('check_in_time')}  |  Check-out: {acc.get('check_out_time')}")
        if acc.get("amenities"):
            print(f"  {'Amenities':<20} {', '.join(acc['amenities'])}")
        if acc.get("link"):
            print(f"  {'Link':<20} {acc.get('link')}")

    print("=" * 60)