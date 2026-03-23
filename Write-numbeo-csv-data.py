import requests
import csv
import time
import random
import os
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
USD = "USD"

# Group item IDs by category
ITEM_CATEGORIES = {
    "restaurants": {
        1:  "Meal, Inexpensive Restaurant",
        2:  "Meal for 2 People, Mid-range Restaurant, Three-course",
        3:  "McMeal at McDonalds (or Equivalent Combo Meal)",
    }
}

def scrape_item(item_id):
    """Scrape all city prices for a single item ID."""
    response = requests.get(
        "https://www.numbeo.com/cost-of-living/prices_by_city.jsp",
        params={"displayCurrency": USD, "itemId": item_id},
        headers=HEADERS,
        timeout=10
    )
    
    if response.status_code != 200:
        print(f"  Warning: status {response.status_code} for item {item_id}")
        return []
    
    soup = BeautifulSoup(response.text, "html.parser")
    rows = []

    for tr in soup.find_all("tr"):
        cells = tr.find_all("td")
        if len(cells) >= 2:
            link = cells[-2].find("a")
            price_cell = cells[-1]
            if link and price_cell:
                location = link.get_text(strip=True)
                price_text = price_cell.get_text(strip=True)
                if "," in location and price_text:
                    try:
                        city, country = location.rsplit(",", 1)
                        price = float(price_text)
                        rows.append({
                            "city": city.strip(),
                            "country": country.strip(),
                            "price_usd": price
                        })
                    except ValueError:
                        continue
    
    return rows

def scrape_category(category_name, item_ids, output_dir="data"):
    """Scrape all item IDs for a category and save to a single CSV."""
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, f"{category_name}.csv")

    # Build fieldnames dynamically - one column per item
    item_names = list(item_ids.values())
    fieldnames = ["city", "country"] + item_names

    # Collect data per city across all items in this category
    city_data = {}  # { "Rome|Italy": { "city": ..., "country": ..., item_name: price } }

    for item_id, item_name in item_ids.items():
        print(f"  Scraping [{category_name}] item {item_id}: {item_name}...")

        rows = scrape_item(item_id)
        print(f"  Got {len(rows)} cities")

        for row in rows:
            key = f"{row['city']}|{row['country']}"
            if key not in city_data:
                city_data[key] = {"city": row["city"], "country": row["country"]}
            city_data[key][item_name] = row["price_usd"]

        # Random delay between requests to avoid getting blocked
        delay = random.uniform(3, 7)
        print(f"  Waiting {delay:.1f}s before next request...")
        time.sleep(delay)

    # Write CSV
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(city_data.values())

    print(f"Saved {len(city_data)} cities to {output_file}\n")

def scrape_all_categories():
    for category_name, item_ids in ITEM_CATEGORIES.items():
        print(f"--- Starting category: {category_name} ---")
        scrape_category(category_name, item_ids)

        # Longer pause between categories
        if category_name != list(ITEM_CATEGORIES.keys())[-1]:
            pause = random.uniform(8, 15)
            print(f"Category done. Pausing {pause:.1f}s before next category...\n")
            time.sleep(pause)

    print("All categories complete.")

if __name__ == "__main__":
    scrape_all_categories()
