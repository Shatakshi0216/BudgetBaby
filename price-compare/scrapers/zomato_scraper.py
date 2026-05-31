import json
import os
import sys

def search_zomato(query, location="Indore"):
    """
    Mock Zomato data - returns realistic restaurant data
    Expanded dataset for better matching coverage
    """
    
    mock_restaurants = {
        "pizza": [
            {"name": "Domino's Pizza", "price": 199},
            {"name": "La Pino'z Pizza", "price": 180},
            {"name": "Pizza Hut", "price": 210},
            {"name": "The Good Bowl", "price": 220},
            {"name": "Oye Aloo", "price": 150},
            {"name": "KFC", "price": 200},
            {"name": "Burger King", "price": 190},
            {"name": "Chick-N-Serve", "price": 160},
            {"name": "Pishori Restaurant", "price": 400},
            {"name": "New Pizza Corner", "price": 170},
            {"name": "Pizza Palace", "price": 185},
            {"name": "Chicago Pizza", "price": 220},
        ],
        "burger": [
            {"name": "McDonald's", "price": 150},
            {"name": "Burger King", "price": 170},
            {"name": "Chick-N-Serve", "price": 140},
            {"name": "KFC", "price": 180},
            {"name": "The Good Bowl", "price": 200},
            {"name": "Biryani By Kilo", "price": 190},
            {"name": "Oye Aloo", "price": 130},
            {"name": "Mac Aloo", "price": 120},
            {"name": "Wow Burger", "price": 160},
        ],
        "biryani": [
            {"name": "Biryani By Kilo", "price": 280},
            {"name": "Pishori Restaurant", "price": 300},
            {"name": "Ambur Biryani", "price": 250},
            {"name": "Oye Aloo", "price": 270},
            {"name": "The Good Bowl", "price": 290},
            {"name": "Paradise Biryani", "price": 320},
            {"name": "Taj Biryani", "price": 310},
            {"name": "Hyderabadi Biryani House", "price": 275},
        ],
        "pasta": [
            {"name": "The Good Bowl", "price": 220},
            {"name": "La Pino'z Pizza", "price": 210},
            {"name": "Domino's Pizza", "price": 200},
            {"name": "Oye Aloo", "price": 190},
            {"name": "Munchbox", "price": 240},
            {"name": "Italian Kitchen", "price": 260},
        ],
        "paneer": [
            {"name": "Oye Aloo", "price": 180},
            {"name": "The Good Bowl", "price": 200},
            {"name": "Pishori Restaurant", "price": 220},
            {"name": "Biryani By Kilo", "price": 210},
        ],
        "dal": [
            {"name": "Oye Aloo", "price": 100},
            {"name": "The Good Bowl", "price": 150},
            {"name": "Biryani By Kilo", "price": 140},
        ],
        "chicken": [
            {"name": "KFC", "price": 180},
            {"name": "Chick-N-Serve", "price": 160},
            {"name": "Biryani By Kilo", "price": 200},
            {"name": "Pishori Restaurant", "price": 250},
            {"name": "The Good Bowl", "price": 220},
        ],
        "samosa": [
            {"name": "Oye Aloo", "price": 40},
            {"name": "The Good Bowl", "price": 60},
        ]
    }
    
    # Get mock data for the query, or provide generic data
    query_lower = query.lower()
    
    # Find matching category
    matching_data = None
    for key in mock_restaurants.keys():
        if key in query_lower or query_lower in key:
            matching_data = mock_restaurants[key]
            break
    
    # Fallback to mixed data
    if not matching_data:
        matching_data = [
            {"name": "Domino's Pizza", "price": 199},
            {"name": "La Pino'z Pizza", "price": 180},
            {"name": "The Good Bowl", "price": 220},
            {"name": "Oye Aloo", "price": 150},
            {"name": "KFC", "price": 200},
            {"name": "Burger King", "price": 190},
            {"name": "Biryani By Kilo", "price": 280},
            {"name": "Pishori Restaurant", "price": 300},
        ]
    
    results = []
    for item in matching_data:
        results.append({
            "platform": "zomato",
            "restaurant": item['name'].lower(),
            "display_restaurant": item['name'],
            "dish_name": query.lower(),
            "price": item['price']
        })
    
    return results

if __name__ == "__main__":
    query = sys.argv[1] if len(sys.argv) > 1 else "pizza"
    location = sys.argv[2] if len(sys.argv) > 2 else "Indore"

    print(f"\n[Zomato] Searching for '{query}' in {location}...\n")
    results = search_zomato(query, location)

    os.makedirs("data", exist_ok=True)
    filename = f"data/zomato_{query.replace(' ', '_')}_{location.lower()}.json"

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"[Zomato] ✅ Retrieved {len(results)} restaurants")
    print(f"[Zomato] Saved to: {filename}\n")
    
    # Print preview
    for r in results[:5]:
        print(f"  • {r['display_restaurant']} - ₹{r['price']}")
