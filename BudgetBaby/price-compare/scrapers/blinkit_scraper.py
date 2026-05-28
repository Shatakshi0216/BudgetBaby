import json
import os
from datetime import datetime
from playwright.sync_api import sync_playwright
from dotenv import load_dotenv

load_dotenv()

LAT = os.getenv("BLINKIT_LAT", "22.7378596")
LON = os.getenv("BLINKIT_LON", "75.83878039999999")

def search_blinkit(query: str) -> list:
    products = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # opens real browser
        context = browser.new_context()
        page = context.new_page()

        captured = []

        def handle_response(response):
            if "layout/search" in response.url and response.status == 200:
                try:
                    data = response.json()
                    snippets = data.get("response", {}).get("snippets", [])
                    captured.extend(snippets)
                except:
                    pass

        page.on("response", handle_response)

        print(f"Opening Blinkit...")
        page.goto(f"https://blinkit.com/s/?q={query}", wait_until="networkidle")
        page.wait_for_timeout(3000)

        for item in captured:
            if item.get("widget_type") != "product_card_snippet_type_2":
                continue
            d = item.get("data", {})
            cart = d.get("atc_action", {}).get("add_to_cart", {}).get("cart_item", {})
            if d.get("product_state") == "out_of_stock":
                continue
            product = {
                "platform":     "blinkit",
                "name":         cart.get("product_name"),
                "brand":        cart.get("brand"),
                "unit":         cart.get("unit"),
                "price":        cart.get("price"),
                "mrp":          cart.get("mrp"),
                "scraped_at":   datetime.utcnow().isoformat(),
            }
            products.append(product)

        browser.close()

    return products

if __name__ == "__main__":
    query = "milk"
    print(f"Searching Blinkit for: '{query}'")
    products = search_blinkit(query)

    if products:
        print(f"\nFound {len(products)} products:\n")
        for p in products:
            print(f"{p['name']} | {p['brand']} | {p['unit']} | Rs{p['price']}")
        os.makedirs("data", exist_ok=True)
        with open(f"data/blinkit_{query}.json", "w") as f:
            json.dump(products, f, indent=2)
        print(f"\nSaved to data/blinkit_{query}.json")
    else:
        print("No products found.")