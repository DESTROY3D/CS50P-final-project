def score_accommodation(property):
    rating = property.get("overall_rating")
    price = property.get("price_per_night")
    review_count = property.get("review_count", 0)

    if not rating or not price:
        return 0

    # Confidence weight — dampens scores from properties with few reviews
    # Approaches 1.0 as review_count grows, stays low for under ~50 reviews
    confidence = review_count / (review_count + 50)

    value_score = (rating / price) * confidence
    return value_score


def get_best_accommodation(accommodation_data, city, nights):
    properties = accommodation_data.get("accommodation_info", [])
    if not properties:
        return None

    best = max(properties, key=lambda p: score_accommodation(p))

    price_per_night = best.get("price_per_night", 0)
    price_per_night_per_traveler = round(price_per_night, 2)
    total_cost_per_traveler = round(price_per_night_per_traveler * nights, 2)

    return {
        "name": best.get("name"),
        "description": best.get("description"),
        "price_per_night": price_per_night,
        "price_per_night_per_traveler": price_per_night_per_traveler,
        "total_cost_per_traveler": total_cost_per_traveler,
        "overall_rating": best.get("overall_rating"),
        "location_rating": best.get("location_rating"),
        "review_count": best.get("review_count"),
        "hotel_class": best.get("hotel_class"),
        "check_in_time": best.get("check_in_time"),
        "check_out_time": best.get("check_out_time"),
        "amenities": best.get("amenities", []),
        "coordinates": best.get("coordinates"),
        "link": best.get("link"),
        "property_token": best.get("property_token"),
        "thumbnail": best.get("thumbnail"),
        "reviews_breakdown": best.get("reviews_breakdown", [])
    }