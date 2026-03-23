from unittest.mock import patch
from project import validate_user_input, process_user_input, double_check_input


def test_validate_user_input():
    # Simulate a user entering valid input for all prompts
    user_inputs = [
        "New York, USA",    # departure city
        "2026-04-01",       # start date
        "2",                # travelers
        "USD",              # currency
        "Paris, France",    # first destination
        "5",                # days in Paris
        "done"              # finish destinations
    ]
    with patch("builtins.input", side_effect=user_inputs):
        result = validate_user_input()

    assert result["departure_city"] == "New York, USA"
    assert result["start_date"] == "2026-04-01"
    assert result["travelers"] == 2
    assert result["currency"] == "USD"
    assert len(result["destinations"]) == 1
    assert result["destinations"][0]["city"] == "Paris, France"
    assert result["destinations"][0]["days"] == 5


def test_process_user_input():
    # Mock get_airport_code so we don't make real API calls
    with patch("project.get_airport_code", side_effect=["CDG", "JFK"]):
        validated_input = {
            "departure_city": "New York, USA",
            "start_date": "2026-04-01",
            "travelers": 2,
            "currency": "USD",
            "destinations": [
                {"city": "Paris, France", "days": 5}
            ]
        }
        result = process_user_input(validated_input)

    assert result["departure_city"] == "New York"
    assert result["departure_country"] == "USA"
    assert result["departure_airport"] == "JFK"
    assert result["start_date"] == "2026-04-01"
    assert result["end_date"] == "2026-04-06"
    assert result["travelers"] == 2
    assert len(result["destinations"]) == 1
    assert result["destinations"][0]["city"] == "Paris"
    assert result["destinations"][0]["airport"] == "CDG"
    assert result["destinations"][0]["arrival_date"] == "2026-04-01"
    assert result["destinations"][0]["departure_date"] == "2026-04-06"


def test_double_check_input():
    processed_input = {
        "departure_city": "New York",
        "departure_country": "USA",
        "departure_airport": "JFK",
        "start_date": "2026-04-01",
        "end_date": "2026-04-06",
        "travelers": 2,
        "currency": "USD",
        "destinations": [
            {
                "city": "Paris",
                "country": "France",
                "airport": "CDG",
                "days": 5,
                "arrival_date": "2026-04-01",
                "departure_date": "2026-04-06"
            }
        ]
    }

    # Test user confirms with "yes"
    with patch("builtins.input", return_value="yes"):
        assert double_check_input(processed_input) == True

    # Test user declines with "no"
    with patch("builtins.input", return_value="no"):
        assert double_check_input(processed_input) == False