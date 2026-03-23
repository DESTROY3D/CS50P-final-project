from dataclasses import dataclass

@dataclass
class RouteOneWay:
    origin: str
    destination: str
    origin_airport: str
    destination_airport: str
    departure_date: str
    travelers: int

@dataclass
class RouteRoundTrip:
    origin: str
    destination: str
    origin_airport: str
    destination_airport: str
    departure_date: str
    return_date: str
    travelers: int

@dataclass
class Destination:
    city: str
    country: str
    arrival_date: str
    departure_date: str
    travelers: int

@dataclass
class WeatherForecast:
    city: str
    country: str
    date: str
    forecast: str # e.g. "Sunny", "Rainy", etc.
    temperature: str