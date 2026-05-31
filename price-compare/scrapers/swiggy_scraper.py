import json
import os
import sys
from playwright.sync_api import sync_playwright
from urllib.parse import quote

def extract_dishes(data):
    dishes = []
    cards = data.get("data", {}).get("cards", [])

    for outer_card in cards:
        grouped = (
            outer_card.get("groupedCard", {})
            .get("cardGroupMap", {})
            .get("DISH", {})
            .get("cards", [])
        )

        for item in grouped:
            try:
                card = item.get("card", {}).get("card", {})

                if card.get("@type") != "type.googleapis.com/swiggy.presentation.food.v2.Dish":
                    continue

                info = card.get("info", {})
                restaurant = (
                    card.get("restaurant", {})
                    .get("info", {})
                    .get("name", "")
                )

                dish_name = info.get("name", "")
                price = (
                    info.get("finalPrice")
                    or info.get("price")
                    or info.get("defaultPrice")
                    or 0
                )

                if isinstance(price, dict):
                    price = int(price.get("units", 0)) * 100

                if restaurant and dish_name and price:
                    dishes.append({
                        "platform": "swiggy",
                        "restaurant": restaurant.lower(),
                        "display_restaurant": restaurant,
                        "dish_name": dish_name.lower(),
                        "price": max(1, int(price) // 100)
                    })

            except Exception as e:
                continue

    return dishes

def search_swiggy(query, location="Indore"):
    final_data = []

    def handle_response(response):
        url = response.url.lower()
        if "restaurants/search/v3" not in url:
            return

        try:
            data = response.json()
            dishes = extract_dishes(data)
            final_data.extend(dishes)
        except Exception as e:
            print(f"[Swiggy] Parse error: {e}")

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            )

            page.on("response", handle_response)

            # Search with location context
            search_url = f"https://www.swiggy.com/search?query={quote(query)}"
            print(f"[Swiggy] Searching: {search_url}")

            page.goto(search_url, wait_until="networkidle", timeout=60000)
            page.wait_for_timeout(5000)
            browser.close()

    except Exception as e:
        print(f"[Swiggy] Error: {e}")

    # Remove duplicates
    unique = []
    seen = set()

    for item in final_data:
        key = (
            item["display_restaurant"],
            item["dish_name"],
            item["price"]
        )
        if key not in seen:
            seen.add(key)
            unique.append(item)

    return unique

if __name__ == "__main__":
    query = sys.argv[1] if len(sys.argv) > 1 else "pizza"
    location = sys.argv[2] if len(sys.argv) > 2 else "Indore"

    print(f"[Swiggy] Fetching '{query}' in {location}...")
    results = search_swiggy(query, location)

    os.makedirs("data", exist_ok=True)
    filename = f"data/swiggy_{query.replace(' ', '_')}_{location.lower()}.json"

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"[Swiggy] ✅ Extracted {len(results)} dishes")