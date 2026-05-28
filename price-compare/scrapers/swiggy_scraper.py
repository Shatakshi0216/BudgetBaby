import json
import os
import re
from datetime import datetime
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup


def parse_swiggy_html(html: str, query: str) -> list:
    soup = BeautifulSoup(html, "html.parser")
    products = []

    cards = soup.find_all(attrs={"data-testid": "search-pl-dish-first-v2-card"})
    print(f"[Swiggy] Found {len(cards)} dish cards")

    for card in cards:
        try:
            # Restaurant name
            rest_el = card.find("div", class_=lambda c: c and "_1P-Lf" in (c or ""))
            # Price container
            price_el = card.find("div", class_=lambda c: c and "_39FMO" in (c or ""))
            # Offer/coupon
            offer_el = card.find("div", class_=lambda c: c and "MrShX" in (c or ""))
            # Rating
            rating_el = card.find("span", class_=lambda c: c and "_30uSg" in (c or ""))
            # Delivery time
            time_el = card.find("div", class_=lambda c: c and "_3SLOM" in (c or ""))
            # Restaurant link
            link_el = card.find("a", href=True)

            restaurant = rest_el.get_text(strip=True).replace("By ", "") if rest_el else ""
            restaurant_url = f"https://www.swiggy.com{link_el['href']}" if link_el else f"https://www.swiggy.com/search?query={query}"

            price_text = price_el.get_text(strip=True) if price_el else ""
            price_nums = re.findall(r'\d+', price_text)
            price = int(price_nums[0]) if price_nums else None

            offer_text = offer_el.get_text(strip=True) if offer_el else ""
            rating = rating_el.get_text(strip=True) if rating_el else ""
            delivery_time = time_el.get_text(strip=True) if time_el else "20-30 MINS"

            # Calculate final price after offer
            final_price = price
            discount_pct = None
            discount_flat = None

            if offer_text:
                if "%" in offer_text:
                    pct = re.findall(r'(\d+)%', offer_text)
                    if pct:
                        discount_pct = int(pct[0])
                        if price:
                            final_price = round(price * (1 - discount_pct / 100))
                elif "ITEMS AT" in offer_text.upper():
                    nums = re.findall(r'\d+', offer_text)
                    if nums:
                        final_price = int(nums[-1])
                elif "OFF" in offer_text.upper():
                    nums = re.findall(r'\d+', offer_text)
                    if nums:
                        discount_flat = int(nums[0])
                        if price:
                            final_price = max(0, price - discount_flat)

            # Get dish name from full card text
            full_text = card.get_text(separator="|", strip=True)
            parts = [p.strip() for p in full_text.split("|") if p.strip()]
            dish_name = parts[0] if parts else query

            if restaurant:
                products.append({
                    "platform":       "swiggy",
                    "dish_name":      dish_name[:60],
                    "restaurant":     restaurant,
                    "restaurant_url": restaurant_url,
                    "mrp":            price,
                    "offer_text":     offer_text,
                    "discount_pct":   discount_pct,
                    "discount_flat":  discount_flat,
                    "final_price":    final_price,
                    "rating":         rating,
                    "delivery_time":  delivery_time,
                    "scraped_at":     datetime.utcnow().isoformat(),
                })
        except:
            continue

    return products


def search_swiggy(query: str) -> list:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        print(f"[Swiggy] Searching for: '{query}'")
        page.goto(
            f"https://www.swiggy.com/search?query={query}",
            wait_until="networkidle",
            timeout=60000
        )
        page.wait_for_timeout(3000)

        try:
            page.locator("text=Dishes").first.click()
            page.wait_for_timeout(2000)
        except:
            pass

        for _ in range(3):
            page.keyboard.press("End")
            page.wait_for_timeout(800)

        html = page.content()
        browser.close()

    os.makedirs("data", exist_ok=True)
    return parse_swiggy_html(html, query)


if __name__ == "__main__":
    query = "pizza"
    results = search_swiggy(query)
    print(f"\nFound {len(results)} dishes")
    os.makedirs("data", exist_ok=True)
    with open(f"data/swiggy_{query.replace(' ','_')}.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"Saved to data/swiggy_{query}.json")
