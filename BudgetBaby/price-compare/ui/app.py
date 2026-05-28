import streamlit as st
import json
import os
import re
import glob
import subprocess
import sys
from datetime import datetime

st.set_page_config(
    page_title="BudgetBaby",
    page_icon="🍕",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500;600&display=swap');

* { font-family: 'DM Sans', sans-serif; box-sizing: border-box; }
.block-container { padding: 2rem 2.5rem; max-width: 1000px; }

.hero { text-align: center; padding: 2rem 0 1rem; }
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 2.8rem;
    font-weight: 800;
    color: #111;
    margin-bottom: 0.3rem;
}
.hero-accent { color: #f97316; }
.hero-sub { font-size: 1rem; color: #6b7280; font-weight: 300; }

.stTextInput > div > div > input {
    border: 2px solid #e5e7eb !important;
    border-radius: 14px !important;
    padding: 0.85rem 1.1rem !important;
    font-size: 1rem !important;
    background: #fafafa !important;
}
.stTextInput > div > div > input:focus {
    border-color: #f97316 !important;
    box-shadow: 0 0 0 3px rgba(249,115,22,0.12) !important;
    background: white !important;
}
.stButton > button {
    background: linear-gradient(135deg, #f97316, #ef4444) !important;
    color: white !important;
    border: none !important;
    border-radius: 14px !important;
    padding: 0.85rem 1.5rem !important;
    font-size: 1rem !important;
    font-weight: 700 !important;
    font-family: 'Syne', sans-serif !important;
    width: 100% !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(249,115,22,0.35) !important;
}

/* Stats */
.stats-row { display: flex; gap: 12px; margin: 1.5rem 0; }
.stat-card {
    flex: 1;
    background: white;
    border: 1.5px solid #f0f0f0;
    border-radius: 14px;
    padding: 1rem;
    text-align: center;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04);
}
.stat-num {
    font-family: 'Syne', sans-serif;
    font-size: 1.6rem;
    font-weight: 800;
    color: #f97316;
}
.stat-lbl { font-size: 0.72rem; color: #9ca3af; text-transform: uppercase; letter-spacing: 0.06em; margin-top: 2px; }

/* Platform cards */
.card {
    background: white;
    border: 1.5px solid #f0f0f0;
    border-radius: 16px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 10px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 1px 6px rgba(0,0,0,0.04);
    transition: all 0.2s;
}
.card:hover { border-color: #f97316; box-shadow: 0 4px 20px rgba(249,115,22,0.1); transform: translateY(-1px); }
.card-best { border-color: #f97316 !important; background: #fff8f5 !important; }

.badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}
.badge-swiggy  { background: #fff0e6; color: #c2410c; }
.badge-zomato  { background: #fef2f2; color: #b91c1c; }

.best-tag {
    display: inline-block;
    background: linear-gradient(135deg, #f97316, #ef4444);
    color: white;
    font-size: 0.65rem;
    font-weight: 700;
    padding: 3px 9px;
    border-radius: 20px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-left: 6px;
}

.dish-name { font-weight: 600; font-size: 0.95rem; color: #111; margin: 5px 0 2px; }
.rest-name { font-size: 0.82rem; color: #6b7280; }
.offer-chip {
    display: inline-block;
    background: #fef9c3;
    color: #854d0e;
    font-size: 0.72rem;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 6px;
    margin-top: 4px;
}
.eta-txt { font-size: 0.78rem; color: #9ca3af; margin-top: 3px; }

.price-main { font-family: 'Syne', sans-serif; font-size: 1.6rem; font-weight: 800; color: #111; }
.price-mrp { font-size: 0.82rem; color: #9ca3af; text-decoration: line-through; }
.price-save { font-size: 0.75rem; color: #16a34a; font-weight: 600; }

.open-btn {
    display: inline-block;
    background: #111;
    color: white !important;
    padding: 7px 16px;
    border-radius: 10px;
    font-size: 0.78rem;
    font-weight: 600;
    text-decoration: none !important;
    margin-top: 8px;
    transition: all 0.2s;
}
.open-btn:hover { background: #f97316; }

.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: #374151;
    margin: 1.5rem 0 0.8rem;
    display: flex;
    align-items: center;
    gap: 6px;
}
.divider { border: none; border-top: 1px solid #f3f4f6; margin: 1rem 0; }
.empty { text-align: center; padding: 3rem; color: #9ca3af; }
.savings-banner {
    background: linear-gradient(135deg, #f0fdf4, #dcfce7);
    border: 1.5px solid #86efac;
    border-radius: 14px;
    padding: 1rem 1.4rem;
    margin-bottom: 1rem;
    text-align: center;
}
.savings-text { font-family: 'Syne', sans-serif; font-size: 1.1rem; font-weight: 700; color: #15803d; }
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────
def run_swiggy(query):
    scraper = "scrapers/swiggy_scraper.py"
    if not os.path.exists(scraper):
        return
    with open(scraper, "r", encoding="utf-8") as f:
        code = f.read()
    code = re.sub(r'query\s*=\s*["\'].*?["\']', f'query = "{query}"', code)
    tmp = "scrapers/_tmp_swiggy.py"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(code)
    subprocess.run([sys.executable, tmp], capture_output=True)
    if os.path.exists(tmp):
        os.remove(tmp)

def run_zomato(query):
    scraper = "scrapers/zomato_scraper.py"
    if not os.path.exists(scraper):
        return
    with open(scraper, "r", encoding="utf-8") as f:
        code = f.read()
    code = re.sub(r'query\s*=\s*["\'].*?["\']', f'query = "{query}"', code)
    tmp = "scrapers/_tmp_zomato.py"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(code)
    subprocess.run([sys.executable, tmp], capture_output=True)
    if os.path.exists(tmp):
        os.remove(tmp)

def load_json(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return []

def get_swiggy_link(query):
    return f"https://www.swiggy.com/search?query={query.replace(' ', '+')}"

def get_zomato_link(query):
    return f"https://www.zomato.com/indore/order-food-online?query={query.replace(' ', '+')}"

def filter_results(items, query):
    q = query.lower().strip()
    words = q.split()
    matched = [
        p for p in items
        if any(w in (p.get("dish_name") or p.get("restaurant") or "").lower() for w in words)
    ]
    return matched if matched else items[:12]


# ── Hero ──────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-title">Budget<span class="hero-accent">Baby</span> 🍕</div>
  <div class="hero-sub">Compare food prices on Swiggy &amp; Zomato — find the best deal with coupons applied</div>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns([4, 1])
with col1:
    query = st.text_input("", placeholder="Search pizza, burger, biryani, pasta...",
                          label_visibility="collapsed", key="q")
with col2:
    go = st.button("🔍 Compare Now")

st.markdown('<hr class="divider">', unsafe_allow_html=True)


# ── Results ───────────────────────────────────────────────
if go and query.strip():
    q = query.strip()
    swiggy_link = get_swiggy_link(q)
    zomato_link = get_zomato_link(q)

    col_s, col_z = st.columns(2)

    with col_s:
        with st.spinner("🟠 Fetching Swiggy..."):
            run_swiggy(q)

    with col_z:
        with st.spinner("🔴 Fetching Zomato..."):
            run_zomato(q)

    # Load data
    sq = q.replace(" ", "_")
    swiggy_data = filter_results(load_json(f"data/swiggy_{sq}.json"), q)
    zomato_data = filter_results(load_json(f"data/zomato_{sq}.json"), q)

    # Sort by final price
    swiggy_sorted = sorted(
        [p for p in swiggy_data if p.get("final_price")],
        key=lambda x: x["final_price"]
    )
    zomato_sorted = sorted(
        [p for p in zomato_data if p.get("final_cost")],
        key=lambda x: x["final_cost"]
    )

    # ── Savings banner ────────────────────────────────────
    if swiggy_sorted and zomato_sorted:
        best_swiggy = swiggy_sorted[0]["final_price"]
        best_zomato = zomato_sorted[0]["final_cost"] or 9999
        if best_swiggy < best_zomato:
            saving = best_zomato - best_swiggy
            st.markdown(f"""
<div class="savings-banner">
  <div class="savings-text">&#127881; Swiggy is cheaper by &#8377;{saving} after coupons!</div>
</div>""", unsafe_allow_html=True)
        elif best_zomato < best_swiggy:
            saving = best_swiggy - best_zomato
            st.markdown(f"""
<div class="savings-banner">
  <div class="savings-text">&#127881; Zomato is cheaper by &#8377;{saving} after coupons!</div>
</div>""", unsafe_allow_html=True)

    # ── Stats ─────────────────────────────────────────────
    total = len(swiggy_sorted) + len(zomato_sorted)
    all_prices = [p["final_price"] for p in swiggy_sorted] + [p["final_cost"] for p in zomato_sorted if p.get("final_cost")]
    
    if all_prices:
        c1, c2, c3, c4 = st.columns(4)
        for col, val, lbl in [
            (c1, f"&#8377;{min(all_prices)}", "Lowest Price"),
            (c2, f"&#8377;{max(all_prices)}", "Highest Price"),
            (c3, str(total), "Results Found"),
            (c4, f"&#8377;{max(all_prices)-min(all_prices)}", "Max Savings"),
        ]:
            col.markdown(f'<div class="stat-card"><div class="stat-num">{val}</div><div class="stat-lbl">{lbl}</div></div>',
                        unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

    # ── Two column results ────────────────────────────────
    left, right = st.columns(2)

    with left:
        st.markdown(f'<div class="section-title">🟠 Swiggy &nbsp;<span style="font-size:0.78rem;color:#9ca3af;font-weight:400">{len(swiggy_sorted)} results</span></div>', unsafe_allow_html=True)

        if swiggy_sorted:
            for i, p in enumerate(swiggy_sorted[:8]):
                dish    = (p.get("dish_name") or "")[:45]
                rest    = (p.get("restaurant") or "")[:35]
                mrp     = p.get("mrp", 0)
                final   = p.get("final_price", mrp)
                offer   = p.get("offer_text", "")
                eta     = p.get("delivery_time", "")
                rating  = p.get("rating", "")
                url     = p.get("restaurant_url") or swiggy_link
                is_best = i == 0

                best_html   = '<span class="best-tag">Best Deal</span>' if is_best else ""
                offer_html  = f'<div class="offer-chip">&#127881; {offer[:30]}</div>' if offer else ""
                mrp_html    = f'<div class="price-mrp">&#8377;{mrp}</div>' if mrp and mrp != final else ""
                save_html   = f'<div class="price-save">You save &#8377;{mrp-final}</div>' if mrp and final and mrp > final else ""
                rating_html = f'&#11088; {rating} &nbsp;' if rating else ""
                eta_html    = f'&#9203; {eta}' if eta else ""

                st.markdown(f"""
<div class="card {'card-best' if is_best else ''}">
  <div style="flex:1;min-width:0">
    <span class="badge badge-swiggy">Swiggy</span>{best_html}
    <div class="dish-name">{dish}</div>
    <div class="rest-name">{rest}</div>
    {offer_html}
    <div class="eta-txt">{rating_html}{eta_html}</div>
  </div>
  <div style="text-align:right;min-width:90px">
    <div class="price-main">&#8377;{final}</div>
    {mrp_html}{save_html}
    <a href="{url}" target="_blank" class="open-btn">Open &#8594;</a>
  </div>
</div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""
<div class="card" style="justify-content:center;flex-direction:column;text-align:center;padding:2rem">
  <div style="font-size:2rem;margin-bottom:0.5rem">🟠</div>
  <div style="color:#6b7280;font-size:0.9rem">No results yet</div>
  <a href="{swiggy_link}" target="_blank" class="open-btn" style="margin:1rem auto 0">Search on Swiggy &#8594;</a>
</div>""", unsafe_allow_html=True)

    with right:
        st.markdown(f'<div class="section-title">🔴 Zomato &nbsp;<span style="font-size:0.78rem;color:#9ca3af;font-weight:400">{len(zomato_sorted)} results</span></div>', unsafe_allow_html=True)

        if zomato_sorted:
            for i, p in enumerate(zomato_sorted[:8]):
                rest    = (p.get("restaurant") or "")[:45]
                cuisines= (p.get("cuisines") or "")[:40]
                cost    = p.get("cost_for_two", 0)
                final   = p.get("final_cost", cost)
                offer   = p.get("offer_text", "")
                eta     = p.get("delivery_time", "")
                rating  = p.get("rating", "")
                url     = p.get("url") or zomato_link
                is_best = i == 0

                best_html   = '<span class="best-tag">Best Deal</span>' if is_best else ""
                offer_html  = f'<div class="offer-chip">&#127881; {offer[:30]}</div>' if offer else ""
                cost_html   = f'<div class="price-mrp">&#8377;{cost} for two</div>' if cost and cost != final else ""
                save_html   = f'<div class="price-save">You save &#8377;{cost-final}</div>' if cost and final and cost > final else ""
                rating_html = f'&#11088; {rating} &nbsp;' if rating else ""
                eta_html    = f'&#9203; {eta}' if eta else ""
                cuisine_html= f'<div class="rest-name">{cuisines}</div>' if cuisines else ""

                st.markdown(f"""
<div class="card {'card-best' if is_best else ''}">
  <div style="flex:1;min-width:0">
    <span class="badge badge-zomato">Zomato</span>{best_html}
    <div class="dish-name">{rest}</div>
    {cuisine_html}
    {offer_html}
    <div class="eta-txt">{rating_html}{eta_html}</div>
  </div>
  <div style="text-align:right;min-width:90px">
    <div class="price-main">&#8377;{final or '?'}</div>
    {cost_html}{save_html}
    <a href="{url}" target="_blank" class="open-btn">Open &#8594;</a>
  </div>
</div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""
<div class="card" style="justify-content:center;flex-direction:column;text-align:center;padding:2rem">
  <div style="font-size:2rem;margin-bottom:0.5rem">🔴</div>
  <div style="color:#6b7280;font-size:0.9rem">No results yet</div>
  <a href="{zomato_link}" target="_blank" class="open-btn" style="margin:1rem auto 0">Search on Zomato &#8594;</a>
</div>""", unsafe_allow_html=True)

elif go and not query.strip():
    st.warning("Please enter a food item to search!")

else:
    # Landing state
    st.markdown("""
<div class="empty">
  <div style="font-size:3.5rem">🍕</div>
  <div style="font-size:1.15rem;font-weight:700;color:#374151;margin-top:0.5rem">Search any food above</div>
  <div style="font-size:0.88rem;margin-top:0.4rem">We compare Swiggy &amp; Zomato prices with coupons applied</div>
</div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("**Try these:**")
    cols = st.columns(5)
    for i, ex in enumerate(["pizza", "burger", "biryani", "pasta", "momos"]):
        with cols[i]:
            if st.button(ex.title(), key=f"ex_{ex}"):
                st.session_state["q"] = ex
                st.rerun()
