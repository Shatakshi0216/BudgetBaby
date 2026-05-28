import json
import os
import re
from datetime import datetime
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup


def parse_zomato_html(html: str, query: str) -> list:
    soup = BeautifulSoup(html, "html.parser")
    restaurants = []

    # Zomato restaurant cards link pattern
    cards = soup.find_all("a", href=re.compile(r"/indore/[^/]+-delivery|/indore/[^/]+/order"))
    
    # Fallback: find all restaurant info links
    if not cards:
        cards = soup.find_all("a", href=re.compile(r"/indore/.*"))
        cards = [c for c in cards if "/info" in c.get("href", "") or "order" in c.get("href", "")]

    print(f"[Zomato] Found {len(cards)} restaurant cards")

    seen = set()
    for card in cards:
        try:
            text = card.get_text(separator="|", strip=True)
            parts = [p.strip() for p in text.split("|") if p.strip()]

            if not parts or len(parts) < 2:
                continue

            name = parts[0]
            if len(name) > 60 or len(name) < 2:
                continue
            if name in seen:
                continue
            seen.add(name)

            # Rating
            rating = ""
            for part in parts:
                if re.match(r'^[3-5]\.\d$', part):
                    rating = part
                    break

            # Cost for two
            cost_for_two = None
            cost_text = ""
            for part in parts:
                if "for two" in part.lower():
                    cost_text = part
                    nums = re.findall(r'\d+', part)
                    if nums:
                        cost_for_two = int(nums[0])
                    break

            # Offer
            offer_text = ""
            for part in parts:
                if "OFF" in part.upper() or "%" in part or "off" in part.lower():
                    offer_text = part
                    break

            # Delivery time
            delivery_time = ""
            for part in parts:
                if "min" in part.lower():
                    delivery_time = part
                    break

            # Cuisines
            cuisines = ""
            for part in parts[1:]:
                if "," in part and len(part) > 8:
                    cuisines = part[:60]
                    break

            href = card.get("href", "")
            url = f"https://www.zomato.com{href}" if href.startswith("/") else href

            # Calculate final cost
            final_cost = cost_for_two
            discount_pct = None
            if offer_text and "%" in offer_text:
                pct = re.findall(r'(\d+)%', offer_text)
                if pct and cost_for_two:
                    discount_pct = int(pct[0])
                    final_cost = round(cost_for_two * (1 - discount_pct / 100))

            restaurants.append({
                "platform":      "zomato",
                "restaurant":    name,
                "cuisines":      cuisines,
                "rating":        rating,
                "cost_for_two":  cost_for_two,
                "offer_text":    offer_text,
                "discount_pct":  discount_pct,
                "final_cost":    final_cost,
                "delivery_time": delivery_time,
                "url":           url,
                "scraped_at":    datetime.utcnow().isoformat(),
            })

        except:
            continue

    return restaurants


def search_zomato(query: str) -> list:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        print(f"[Zomato] Searching for: '{query}'")

        # Go to Zomato order page
        page.goto(
            "https://www.zomato.com/indore/order-food-online",
            wait_until="domcontentloaded",
            timeout=60000
        )
        page.wait_for_timeout(3000)

        # Search
        try:
            search_box = page.locator("input[placeholder*='earch']").first
            search_box.click()
            search_box.fill(query)
            page.wait_for_timeout(500)
            page.keyboard.press("Enter")
            page.wait_for_timeout(4000)
        except:
            page.goto(
                f"https://www.zomato.com/indore/restaurants?q={query}",
                wait_until="domcontentloaded",
                timeout=60000
            )
            page.wait_for_timeout(4000)

        for _ in range(3):
            page.keyboard.press("End")
            page.wait_for_timeout(800)

        html = page.content()
        browser.close()

    os.makedirs("data", exist_ok=True)
    with open("data/zomato_debug.html", "w", encoding="utf-8") as f:
        f.write(html)

    return parse_zomato_html(html, query)


if __name__ == "__main__":
    query = "pizza"
    results = search_zomato(query)
    print(f"\nFound {len(results)} restaurants")
    os.makedirs("data", exist_ok=True)
    with open(f"data/zomato_{query.replace(' ','_')}.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"Saved to data/zomato_{query}.json")
