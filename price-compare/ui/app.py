import json
import os
import subprocess
import sys
from datetime import datetime
import streamlit as st
from rapidfuzz import fuzz
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# =========================
# PATHS
# =========================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, ".."))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
SCRAPER_DIR = os.path.join(PROJECT_ROOT, "scrapers")

os.makedirs(DATA_DIR, exist_ok=True)

# =========================
# ML-BASED SIMILARITY
# =========================

def calculate_ml_similarity(text1, text2):
    """ML-based semantic similarity using TF-IDF + Cosine"""
    if not text1 or not text2:
        return 0.0
    
    vectorizer = TfidfVectorizer(analyzer='char', ngram_range=(2, 3))
    try:
        tfidf = vectorizer.fit_transform([text1.lower(), text2.lower()])
        similarity = cosine_similarity(tfidf[0], tfidf[1])[0][0]
        return float(similarity)
    except:
        return fuzz.token_sort_ratio(text1, text2) / 100

def calculate_hybrid_similarity(text1, text2):
    """Hybrid: Fuzzy + ML"""
    fuzzy_score = fuzz.token_sort_ratio(text1, text2) / 100
    ml_score = calculate_ml_similarity(text1, text2)
    return (fuzzy_score * 0.4 + ml_score * 0.6)

# =========================
# LOAD JSON
# =========================

def load_json(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return []

# =========================
# RUN SCRAPER (SUPPRESS WARNINGS)
# =========================

def run_scraper(scraper_path, query, location):
    try:
        result = subprocess.run(
            [sys.executable, scraper_path, query, location],
            cwd=PROJECT_ROOT,
            capture_output=True,
            timeout=120,
            text=True
        )
    except subprocess.TimeoutExpired:
        st.error(f"Scraper timeout")
    except Exception as e:
        pass

# =========================
# PAGE CONFIG
# =========================

st.set_page_config(
    page_title="BudgetBaby AI 🍕",
    page_icon="🍕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================
# CUSTOM CSS
# =========================

st.markdown("""
<style>
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

.main-title {
    font-size: 3.5rem;
    font-weight: 900;
    text-align: center;
    margin-bottom: 10px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -1px;
}

.sub-title {
    text-align: center;
    color: #999;
    margin-bottom: 30px;
    font-size: 1.1rem;
    font-weight: 600;
}

.search-container {
    background: white;
    padding: 30px;
    border-radius: 20px;
    box-shadow: 0 15px 50px rgba(0,0,0,0.15);
    margin-bottom: 40px;
    backdrop-filter: blur(10px);
}

.result-card {
    background: linear-gradient(135deg, #ffffff 0%, #f9faff 100%);
    border-radius: 20px;
    padding: 30px;
    margin-bottom: 25px;
    border: 1px solid #e8ecff;
    box-shadow: 0 8px 25px rgba(102, 126, 234, 0.1);
    transition: all 0.3s ease;
}

.result-card:hover {
    transform: translateY(-8px);
    box-shadow: 0 15px 40px rgba(102, 126, 234, 0.2);
}

.dish-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 25px;
    padding-bottom: 20px;
    border-bottom: 2px solid #f0f2ff;
}

.restaurant-name {
    font-size: 1.6rem;
    font-weight: 800;
    color: #1a1a1a;
}

.dish-name {
    font-size: 0.95rem;
    color: #888;
    font-weight: 600;
    margin-top: 5px;
}

.ai-badge {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 10px 18px;
    border-radius: 25px;
    font-size: 0.95rem;
    font-weight: 700;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
}

.comparison-row {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
    margin-bottom: 25px;
}

.platform-card {
    background: white;
    border-radius: 15px;
    padding: 20px;
    text-align: center;
    border: 2px solid transparent;
    transition: all 0.3s ease;
}

.platform-card.swiggy {
    border-color: #ff9800;
    background: linear-gradient(135deg, rgba(255, 152, 0, 0.05), rgba(255, 152, 0, 0.02));
}

.platform-card.swiggy:hover {
    border-color: #ff9800;
    box-shadow: 0 8px 20px rgba(255, 152, 0, 0.2);
}

.platform-card.zomato {
    border-color: #ef1c25;
    background: linear-gradient(135deg, rgba(239, 28, 37, 0.05), rgba(239, 28, 37, 0.02));
}

.platform-card.zomato:hover {
    border-color: #ef1c25;
    box-shadow: 0 8px 20px rgba(239, 28, 37, 0.2);
}

.platform-name {
    font-size: 1.1rem;
    font-weight: 700;
    margin-bottom: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
}

.platform-price {
    font-size: 2.2rem;
    font-weight: 900;
    margin-bottom: 10px;
}

.platform-price.swiggy {
    color: #ff9800;
}

.platform-price.zomato {
    color: #ef1c25;
}

.cheaper-badge {
    background: linear-gradient(135deg, #34d399 0%, #10b981 100%);
    color: white;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 700;
    display: inline-block;
}

.savings-box {
    background: linear-gradient(135deg, #fcd34d 0%, #fbbf24 100%);
    color: #78350f;
    padding: 20px;
    border-radius: 15px;
    text-align: center;
    font-weight: 700;
    font-size: 1.1rem;
    box-shadow: 0 4px 15px rgba(252, 211, 77, 0.3);
}

.info-text {
    color: #666;
    font-size: 0.95rem;
    margin-bottom: 15px;
}

</style>
""", unsafe_allow_html=True)

# =========================
# SIDEBAR
# =========================

st.sidebar.title("⚙️ Settings")
location = st.sidebar.selectbox(
    "📍 Select Location",
    ["Indore", "Delhi", "Mumbai", "Bangalore", "Hyderabad", "Pune", "Ahmedabad"],
    index=0
)

st.sidebar.markdown("---")
st.sidebar.info(
    "🤖 **AI-Powered Matching**\n\n"
    "Uses ML + Fuzzy Matching for accurate dish comparison."
)

st.sidebar.markdown("---")
st.sidebar.markdown("**Made with ❤️ for Budget-Conscious Foodies**")

# =========================
# HEADER
# =========================

st.markdown(
    '<div class="main-title">🍕 BudgetBaby AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">Real-Time AI-Powered Food Price Comparator</div>',
    unsafe_allow_html=True
)

st.markdown('<div class="search-container">', unsafe_allow_html=True)

col1, col2 = st.columns([4, 1])

with col1:
    query = st.text_input(
        "🔍 Search Dish",
        placeholder="e.g., pizza, burger, aloo tikki, biryani...",
        label_visibility="collapsed"
    )

with col2:
    search_btn = st.button("🔎 Compare", use_container_width=True, type="primary")

st.markdown('</div>', unsafe_allow_html=True)

# =========================
# MAIN LOGIC
# =========================

if search_btn:
    if query.strip():
        q = query.strip()
        sq = q.replace(" ", "_")

        swiggy_scraper = os.path.join(SCRAPER_DIR, "swiggy_scraper.py")
        zomato_scraper = os.path.join(SCRAPER_DIR, "zomato_scraper.py")

        swiggy_json = os.path.join(DATA_DIR, f"swiggy_{sq}_{location.lower()}.json")
        zomato_json = os.path.join(DATA_DIR, f"zomato_{sq}_{location.lower()}.json")

        with st.spinner("🔄 Fetching live prices..."):
            run_scraper(swiggy_scraper, q, location)
            run_scraper(zomato_scraper, q, location)

        swiggy_items = load_json(swiggy_json)
        zomato_items = load_json(zomato_json)

        if not swiggy_items or not zomato_items:
            st.error("❌ No data found. Please try another dish.")
            st.info("💡 Try: pizza, burger, biryani, or pasta")
        else:
            matched_indices = set()
            results = []

            # AI MATCHING ENGINE
            for s_item in swiggy_items:
                best_match = None
                best_score = 0
                best_idx = -1

                for idx, z_item in enumerate(zomato_items):
                    if idx in matched_indices:
                        continue

                    restaurant_score = calculate_hybrid_similarity(
                        s_item["restaurant"],
                        z_item["restaurant"]
                    )

                    dish_score = calculate_hybrid_similarity(
                        s_item["dish_name"],
                        z_item["dish_name"]
                    )

                    price_diff = abs(s_item["price"] - z_item["price"])
                    price_score = 1.0 if price_diff <= 100 else max(0, 1 - (price_diff / 500))

                    final_score = (
                        restaurant_score * 0.3 +
                        dish_score * 0.5 +
                        price_score * 0.2
                    )

                    if final_score > best_score:
                        best_score = final_score
                        best_match = z_item
                        best_idx = idx

                if best_score >= 0.60 and best_match and best_match["price"] > 0:
                    matched_indices.add(best_idx)

                    savings = abs(s_item["price"] - best_match["price"])
                    cheaper = "swiggy" if s_item["price"] < best_match["price"] else "zomato"

                    results.append({
                        "restaurant": s_item["display_restaurant"],
                        "dish_name": s_item["dish_name"],
                        "swiggy": s_item,
                        "zomato": best_match,
                        "score": int(best_score * 100),
                        "savings": savings,
                        "cheaper": cheaper
                    })

            # DISPLAY RESULTS
            if results:
                results.sort(key=lambda x: x["savings"], reverse=True)

                st.success(f"✅ Found {len(results)} matching dishes")
                st.markdown("---")

                for item in results:
                    s = item["swiggy"]
                    z = item["zomato"]

                    with st.container():
                        st.markdown(f'<div class="result-card">', unsafe_allow_html=True)
                        
                        # Header with restaurant name and AI match
                        col_header1, col_header2 = st.columns([3, 1])
                        with col_header1:
                            st.markdown(f'<div class="dish-header"><div><div class="restaurant-name">🏪 {item["restaurant"]}</div><div class="dish-name">{item["dish_name"].title()}</div></div></div>', unsafe_allow_html=True)
                        with col_header2:
                            st.markdown(f'<div style="text-align: right;"><div class="ai-badge">🤖 {item["score"]}% Match</div></div>', unsafe_allow_html=True)

                        # Comparison row: Swiggy vs Zomato
                        col_swiggy, col_zomato = st.columns(2)

                        with col_swiggy:
                            cheaper_swiggy = item["cheaper"] == "swiggy"
                            badge_html = '<div class="cheaper-badge">💰 Cheaper</div>' if cheaper_swiggy else ''
                            st.markdown(f'''
                            <div class="platform-card swiggy">
                                <div class="platform-name">🟠 Swiggy {badge_html}</div>
                                <div class="platform-price swiggy">₹{s["price"]}</div>
                            </div>
                            ''', unsafe_allow_html=True)

                        with col_zomato:
                            cheaper_zomato = item["cheaper"] == "zomato"
                            badge_html = '<div class="cheaper-badge">💰 Cheaper</div>' if cheaper_zomato else ''
                            st.markdown(f'''
                            <div class="platform-card zomato">
                                <div class="platform-name">🔴 Zomato {badge_html}</div>
                                <div class="platform-price zomato">₹{z["price"]}</div>
                            </div>
                            ''', unsafe_allow_html=True)

                        # Savings banner
                        st.markdown(f'<div class="savings-box">💵 Save ₹{item["savings"]} by ordering from {item["cheaper"].upper()}</div>', unsafe_allow_html=True)
                        
                        st.markdown('</div>', unsafe_allow_html=True)

            else:
                st.warning("⚠️ No comparable dishes found. Try a different search!")

    else:
        st.info("👆 Enter a dish name to start comparing prices!")
