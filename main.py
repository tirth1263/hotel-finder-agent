from __future__ import annotations

import asyncio
import json
import os
from datetime import date, datetime, timedelta
from typing import Any

import streamlit as st
from dotenv import load_dotenv

from hotel_finder.agent import DEFAULT_MODEL, run_hotel_agent
from hotel_finder.query_builder import (
    QUICK_SEARCH_TEMPLATES,
    build_advanced_query,
    build_listing_details_query,
    build_quick_query,
)
from hotel_finder.validation import validate_search_params


load_dotenv()


def get_secret_value(name: str) -> str:
    try:
        return str(st.secrets.get(name, ""))
    except Exception:
        return ""


def ensure_session_state() -> None:
    st.session_state.setdefault("search_results", None)
    st.session_state.setdefault("search_history", [])


def save_result(query: str, mode: str, result: str, params: dict[str, Any]) -> None:
    payload = {
        "query": query,
        "mode": mode,
        "result": result,
        "parameters": params,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    st.session_state.search_results = payload
    st.session_state.search_history.insert(0, payload)
    st.session_state.search_history = st.session_state.search_history[:10]


def render_result_tools() -> None:
    if not st.session_state.search_results:
        return

    results = st.session_state.search_results
    st.divider()
    st.subheader("Search Results")
    st.caption(f"{results['mode']} completed at {results['timestamp']}")
    st.markdown(results["result"])

    export_data = json.dumps(results, indent=2, default=str)
    st.download_button(
        "Download JSON",
        data=export_data,
        file_name=f"hotel_search_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        mime="application/json",
        use_container_width=True,
    )


def execute_search(
    *,
    query: str,
    mode: str,
    params: dict[str, Any],
    api_key: str,
) -> None:
    if not query.strip():
        st.error("Please enter a search query before running the agent.")
        return

    ok, message = validate_search_params(params, mode)
    if not ok:
        st.error(message)
        return
    if not api_key:
        st.error("Please add your Nebius API key in the sidebar or deployment secrets.")
        return

    progress = st.progress(0)
    status = st.empty()

    try:
        status.text("Initializing MCP hotel search tools...")
        progress.progress(20)
        status.text("Connecting to property data...")
        progress.progress(45)
        status.text("Running the AI agent...")
        progress.progress(70)
        result = asyncio.run(run_hotel_agent(query, params, api_key))
        progress.progress(100)
        status.text("Search complete.")
        save_result(query, mode, result, params)
    finally:
        progress.empty()
        status.empty()


st.set_page_config(
    page_title="Hotel Finder Agent",
    page_icon="assets/hotel-finder-mark.svg",
    layout="wide",
    initial_sidebar_state="expanded",
)

ensure_session_state()

st.markdown(
    """
    <style>
    .main .block-container { padding-top: 2rem; max-width: 1180px; }
    .hero {
        border-left: 6px solid #0f766e;
        padding: 1rem 1.25rem;
        background: #ffffff;
        box-shadow: 0 10px 30px rgba(23, 35, 38, 0.07);
        margin-bottom: 1rem;
    }
    .metric-strip {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: .75rem;
        margin: .75rem 0 1.25rem;
    }
    .metric-strip div {
        background: #eef8f6;
        border: 1px solid #cce8e3;
        padding: .75rem;
        border-radius: 8px;
        color: #172326;
    }
    @media (max-width: 760px) {
        .metric-strip { grid-template-columns: 1fr; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    if os.path.exists("assets/hotel-finder-mark.svg"):
        st.image("assets/hotel-finder-mark.svg", width=96)

    st.header("Configuration")

    stored_api_key = os.getenv("NEBIUS_API_KEY") or get_secret_value("NEBIUS_API_KEY")
    api_key_input = st.text_input(
        "Nebius API Key",
        value="",
        type="password",
        placeholder="Use env/secrets or paste a key",
        help="Required for live AI-powered searches.",
    )
    api_key = api_key_input or stored_api_key

    st.divider()
    st.subheader("AI Model")
    model_options = list(
        dict.fromkeys(
            [
                os.getenv("DEFAULT_MODEL", DEFAULT_MODEL),
                "deepseek-ai/DeepSeek-V3-0324",
                "Qwen/Qwen3-30B-A3B",
                "Qwen/Qwen2.5-32B-Instruct",
                "meta-llama/Llama-3.3-70B-Instruct",
            ]
        )
    )
    model_id = st.selectbox(
        "Model",
        model_options,
        index=0,
    )
    temperature = st.slider(
        "Response Creativity",
        min_value=0.0,
        max_value=1.0,
        value=float(os.getenv("DEFAULT_TEMPERATURE", "0.3")),
        step=0.05,
    )

    st.divider()
    st.subheader("Search Controls")
    request_timeout = st.slider("Request Timeout", 10, 90, 35, help="Seconds")
    max_results = st.slider("Max Results", 5, 50, 20)
    ignore_robots_txt = st.toggle(
        "Bypass robots.txt restrictions",
        value=os.getenv("AIRBNB_MCP_IGNORE_ROBOTS_TXT", "true").lower() == "true",
    )

    if st.button("Clear Results", use_container_width=True):
        st.session_state.search_results = None
        st.rerun()

st.markdown(
    """
    <section class="hero">
      <h1>Advanced Hotel Finder Agent</h1>
      <p>
        Search hotels and stays with natural language, structured filters,
        AI ranking, MCP-powered listing discovery, and exportable results.
      </p>
    </section>
    <section class="metric-strip">
      <div><strong>3 search modes</strong><br>Quick, advanced, and listing details.</div>
      <div><strong>MCP integration</strong><br>OpenBNB Airbnb server through npx.</div>
      <div><strong>Deploy-ready</strong><br>Streamlit, Docker, Render, and GitHub Pages assets.</div>
    </section>
    """,
    unsafe_allow_html=True,
)

base_params = {
    "timeout": request_timeout,
    "max_results": max_results,
    "model_id": model_id,
    "temperature": temperature,
    "ignore_robots_txt": ignore_robots_txt,
}

quick_tab, advanced_tab, details_tab, history_tab = st.tabs(
    ["Quick Search", "Advanced Search", "Listing Details", "Saved Results"]
)

with quick_tab:
    st.subheader("Quick Hotel Search")
    with st.form("quick_search_form"):
        col1, col2 = st.columns([2, 1])
        with col1:
            quick_location = st.text_input(
                "Location",
                value="New York, USA",
                placeholder="City, state, region, or neighborhood",
            )
        with col2:
            quick_type = st.selectbox("Search Type", list(QUICK_SEARCH_TEMPLATES))

        generated_quick_query = build_quick_query(quick_location, quick_type)
        quick_query = st.text_area(
            "Query",
            value=generated_quick_query,
            height=110,
            placeholder="Describe the hotel experience you want.",
        )
        submitted = st.form_submit_button("Execute Hotel Search", type="primary")

    if submitted:
        params = {
            **base_params,
            "search_mode": "Quick Search",
            "location": quick_location,
        }
        execute_search(query=quick_query, mode="Quick Search", params=params, api_key=api_key)

with advanced_tab:
    st.subheader("Advanced Hotel Search")
    with st.form("advanced_search_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            adv_location = st.text_input("Destination", value="Paris, France")
        with col2:
            checkin_date = st.date_input("Check-in", value=date.today() + timedelta(days=14))
        with col3:
            checkout_date = st.date_input("Check-out", value=date.today() + timedelta(days=17))

        st.markdown("Guest Information")
        guest_cols = st.columns(4)
        with guest_cols[0]:
            adults = st.number_input("Adults", min_value=1, max_value=12, value=2)
        with guest_cols[1]:
            children = st.number_input("Children", min_value=0, max_value=10, value=0)
        with guest_cols[2]:
            infants = st.number_input("Infants", min_value=0, max_value=5, value=0)
        with guest_cols[3]:
            pets = st.number_input("Pets", min_value=0, max_value=5, value=0)

        price_min, price_max = st.slider(
            "Nightly Price Range",
            min_value=0,
            max_value=1500,
            value=(100, 450),
            step=25,
        )

        pref_cols = st.columns(2)
        with pref_cols[0]:
            room_type = st.selectbox(
                "Room Type",
                ["Any", "Single Room", "Double Room", "Suite", "Family Room", "Executive Room"],
            )
        with pref_cols[1]:
            star_rating = st.selectbox(
                "Minimum Star Rating",
                ["Any", "3 Stars", "4 Stars", "5 Stars"],
            )

        amenities = st.multiselect(
            "Amenities",
            [
                "WiFi",
                "Pool",
                "Gym",
                "Spa",
                "Restaurant",
                "Bar",
                "Parking",
                "Pet Friendly",
                "Business Center",
                "Airport Shuttle",
                "Room Service",
                "Concierge",
                "Kitchen",
                "Washer",
            ],
            default=["WiFi"],
        )
        preferences = st.text_input(
            "Custom Preferences",
            placeholder="Near transit, quiet room, skyline view, flexible cancellation...",
        )

        advanced_query = build_advanced_query(
            location=adv_location,
            checkin=checkin_date,
            checkout=checkout_date,
            adults=adults,
            children=children,
            infants=infants,
            pets=pets,
            price_min=price_min,
            price_max=price_max,
            room_type=room_type,
            star_rating=star_rating,
            amenities=amenities,
            preferences=preferences,
        )
        advanced_query = st.text_area("Generated Query", value=advanced_query, height=120)
        submitted = st.form_submit_button("Execute Advanced Search", type="primary")

    if submitted:
        params = {
            **base_params,
            "search_mode": "Advanced Search",
            "location": adv_location,
            "checkin": checkin_date.isoformat(),
            "checkout": checkout_date.isoformat(),
            "adults": adults,
            "children": children,
            "infants": infants,
            "pets": pets,
            "price_min": price_min,
            "price_max": price_max,
            "room_type": room_type,
            "star_rating": star_rating,
            "amenities": amenities,
            "preferences": preferences,
        }
        execute_search(
            query=advanced_query,
            mode="Advanced Search",
            params=params,
            api_key=api_key,
        )

with details_tab:
    st.subheader("Hotel or Listing Details")
    with st.form("listing_details_form"):
        hotel_identifier = st.text_input(
            "Hotel ID or Name",
            placeholder="Listing ID, hotel name, or exact property title",
        )
        details_location = st.text_input(
            "Location",
            placeholder="Optional city or neighborhood for better accuracy",
        )
        details_query = build_listing_details_query(hotel_identifier, details_location)
        details_query = st.text_area("Details Query", value=details_query, height=120)
        submitted = st.form_submit_button("Get Listing Details", type="primary")

    if submitted:
        params = {
            **base_params,
            "search_mode": "Listing Details",
            "hotel_identifier": hotel_identifier,
            "location": details_location,
        }
        execute_search(
            query=details_query,
            mode="Listing Details",
            params=params,
            api_key=api_key,
        )

with history_tab:
    st.subheader("Saved Search History")
    if not st.session_state.search_history:
        st.info("Search results will appear here during this session.")
    else:
        for index, item in enumerate(st.session_state.search_history, start=1):
            with st.expander(f"{index}. {item['mode']} - {item['timestamp']}"):
                st.code(item["query"], language="text")
                st.markdown(item["result"])

render_result_tools()
