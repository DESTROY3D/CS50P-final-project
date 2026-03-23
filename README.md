# Travel Estimation Tool
### CS50P Final Project

A command-line travel planning tool that estimates the cost of a multi-destination trip. Given a departure city, travel dates, and a list of destinations, the tool fetches real-time flight prices, accommodation options, weather forecasts, and local cost-of-living data, then produces a formatted itinerary with a full cost breakdown per person.

---

## Features

- Multi-destination itinerary planning with automatic date calculation
- Flight price lookup for outbound and return legs via Google Flights
- Automatic train/flight selection between destinations based on travel time
- Train pricing via Google search answer boxes (SerpAPI)
- Accommodation scoring and best-value selection per destination
- Historical weather averages per destination using climate model data
- Local cost estimates for food, drink, and public transport
- Formatted terminal output with full itinerary and cost breakdown
- Output saved to `output.json` for further use

---

## Pipeline

The application follows an ETL (Extract, Transform, Load) architecture:

1. **Input** — The user provides a departure city, start date, number of travelers, currency, and a list of destinations with planned days per city. Input is validated and airport codes are resolved before processing begins.

2. **Extract** — Raw data is fetched from external APIs in parallel across four domains:
   - Transportation (flights and inter-destination transit)
   - Accommodation (hostel/hotel listings with ratings and reviews)
   - Weather (historical climate averages across 7 climate models)
   - Miscellaneous costs (meals, coffee, local transport prices)

3. **Transform** — Raw data is processed into a structured itinerary. Accommodation is scored by value (rating relative to price, weighted by review count). Costs are normalized to per-person figures. The itinerary is structured as a linear sequence of destination and transit entries.

4. **Load** — The transformed itinerary is displayed in the terminal as a formatted report and saved to `output.json`.

---

## Project Structure

```
├── project.py                  # Entry point — input, orchestration, output
├── utils.py                    # Airport code lookup and caching
├── config.py                   # API keys and configuration
├── test_project.py             # Pytest tests for input functions
├── extract/
│   ├── transportation.py       # Flight and transit data extraction
│   ├── accomodation.py         # Accommodation listings extraction
│   ├── weather.py              # Climate data extraction
│   └── misc.py                 # Local cost data extraction
├── transform/
│   ├── transform.py            # Main transform orchestration
│   ├── accommodation.py        # Accommodation scoring logic
│   └── costs.py                # Cost calculation helpers
└── load/
    └── display.py              # Terminal display formatting
```

---

## APIs Used

| API | Purpose |
|-----|---------|
| [SerpAPI — Google Flights](https://serpapi.com/google-flights-api) | Flight prices and schedules |
| [SerpAPI — Google Search](https://serpapi.com/search-api) | Train pricing via answer boxes |
| [Google Maps Distance Matrix API](https://developers.google.com/maps/documentation/distance-matrix) | Transit time between destinations |
| [Google Hotels via SerpAPI](https://serpapi.com/google-hotels-api) | Accommodation listings and ratings |
| [Open-Meteo Climate API](https://open-meteo.com/en/docs/climate-api) | Historical weather averages |
| [Numbeo / REST Countries](https://restcountries.com/) | Local cost of living data and country coordinates |

---

## Setup

1. Clone the repository and create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Add your API keys to `config.py`:
```python
SERPAPI_KEY = "your_serpapi_key"
GOOGLEAPI_KEY = "your_google_api_key"
```

4. Run the application:
```bash
python project.py
```

---

## Running Tests

```bash
python -m pytest test_project.py -v
```

---

## Example Output

```
============================================================
  TRIP SUMMARY
============================================================
  Destinations : Munich → Vienna → Budapest
  Total Days   : 12
  Travelers    : 2
  Est. Cost    : $1,842.30 per person
------------------------------------------------------------
  COST BREAKDOWN (per person)
------------------------------------------------------------
  Flights (Home in/out)          $  890.00
  Inter-destination Transport    $   33.00
  Accommodation                  $  254.50
  Food & Drink                   $  567.80
  Local Transport                $   97.00
============================================================

  🚆  [TRAIN] Munich → Vienna
  ----------------------------------------
  Date                 2026-04-06
  Duration             3h 56m
  Price (per person)   $26.00
  Cheapest Route       $52 (3h 56m fastest)
  Daily Trains         58
...
```

---

## AI Tools Used

This project was developed with assistance from **Claude (Anthropic)**, used throughout the development process for:

- Reviewing and debugging extract layer output (JSON structure, data quality issues)
- Designing the ETL pipeline architecture and data schemas
- Writing and refactoring Python functions across all layers
- Identifying bugs in cost calculation logic and data normalization
- Strategizing the transform layer output shape and itinerary structure

Claude Sonnet 4.6 was accessed via [claude.ai](https://claude.ai).