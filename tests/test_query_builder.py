from datetime import date

from hotel_finder.query_builder import (
    build_advanced_query,
    build_listing_details_query,
    build_quick_query,
    format_guest_summary,
)


def test_build_quick_query() -> None:
    assert build_quick_query("Tokyo", "Luxury Hotels") == "Find luxury and premium hotels in Tokyo"


def test_format_guest_summary_pluralizes_counts() -> None:
    assert format_guest_summary(adults=2, children=1, infants=0, pets=1) == "2 adults, 1 child, 1 pet"


def test_build_advanced_query_includes_filters() -> None:
    query = build_advanced_query(
        location="Rome",
        checkin=date(2026, 8, 1),
        checkout=date(2026, 8, 4),
        adults=2,
        price_min=100,
        price_max=300,
        room_type="Suite",
        star_rating="4 Stars",
        amenities=["WiFi", "Pool"],
        preferences="near historic sites",
    )

    assert "Rome" in query
    assert "2026-08-01 to 2026-08-04" in query
    assert "between $100 and $300" in query
    assert "suite" in query
    assert "WiFi, Pool" in query


def test_build_listing_details_query() -> None:
    query = build_listing_details_query("Grand Hotel", "Paris")
    assert "Grand Hotel" in query
    assert "Paris" in query

