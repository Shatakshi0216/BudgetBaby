import json
import os
from datetime import datetime
from playwright.sync_api import sync_playwright

def search_zepto(query: str) -> list:
    products = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        print(f"Opening Zepto...")
        page.goto(f"https://www.zeptonow.com/search?query={query}", wait_until="networkidle")
        page.wait_for_timeout(5000)

        # Take screenshot to see what's on the page
        page.screenshot(path="data/zepto_debug.png")
        print("Screenshot saved to data/zepto_debug.png")

        # Try multiple possible selectors
        html = page.content()
        
        # Save raw HTML for inspection
        with open("data/zepto_page.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("HTML saved to data/zepto_page.html")

        browser.close()

    return products

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    search_zepto("bread")
    print("Check data/zepto_debug.png and data/zepto_page.html")