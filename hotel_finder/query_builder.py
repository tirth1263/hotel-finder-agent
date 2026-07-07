from __future__ import annotations

from collections.abc import Iterable
from datetime import date


QUICK_SEARCH_TEMPLATES: dict[str, str] = {
    "Find Hotels": "Find available hotels in {location}",
    "Best Deals": "Find hotels with the best value and current deals in {location}",
    "Luxury Hotels": "Find luxury and premium hotels in {location}",
    "Budget Options": "Find budget-friendly and highly rated hotels in {location}",
    "Family Stays": "Find family-friendly hotels in {location}",
    "Business Travel": "Find business-friendly hotels in {location}",
    "Custom Query": "",
}


def normalize_list(values: Iterable[str] | None) -> list[str]:
    """Return clean, non-empty string values while preserving order."""
    if not values:
        return []
    return [value.strip() for value in values if value and value.strip()]


def build_quick_query(location: str, search_type: str) -> str:
    """Build a natural-language quick search query."""
    location = location.strip()
    template = QUICK_SEARCH_TEMPLATES.get(search_type, "")
    if not template:
        return ""
    return template.format(location=location)


def format_guest_summary(
    adults: int = 1,
    children: int = 0,
    infants: int = 0,
    pets: int = 0,
) -> str:
    """Format guest counts for the agent prompt."""
    parts: list[str] = []
    if adults:
        parts.append(f"{adults} adult{'s' if adults != 1 else ''}")
    if children:
        parts.append(f"{children} child{'ren' if children != 1 else ''}")
    if infants:
        parts.append(f"{infants} infant{'s' if infants != 1 else ''}")
    if pets:
        parts.append(f"{pets} pet{'s' if pets != 1 else ''}")
    return ", ".join(parts)


def build_advanced_query(
    *,
    location: str,
    checkin: date | None = None,
    checkout: date | None = None,
    adults: int = 1,
    children: int = 0,
    infants: int = 0,
    pets: int = 0,
    price_min: int | None = None,
    price_max: int | None = None,
    room_type: str = "Any",
    star_rating: str = "Any",
    amenities: Iterable[str] | None = None,
    preferences: str = "",
) -> str:
    """Build a rich hotel-search query from structured filters."""
    query_parts = [f"Find hotels in {location.strip()}"]

    if checkin and checkout:
        query_parts.append(f"for {checkin.isoformat()} to {checkout.isoformat()}")

    guests = format_guest_summary(adults, children, infants, pets)
    if guests:
        query_parts.append(f"for {guests}")

    if price_min is not None or price_max is not None:
        if price_min is not None and price_max is not None:
            query_parts.append(f"priced between ${price_min} and ${price_max} per night")
        elif price_min is not None:
            query_parts.append(f"priced from ${price_min} per night")
        else:
            query_parts.append(f"priced up to ${price_max} per night")

    if room_type and room_type != "Any":
        query_parts.append(f"with a preference for {room_type.lower()}")

    if star_rating and star_rating != "Any":
        query_parts.append(f"with at least {star_rating.lower()}")

    clean_amenities = normalize_list(amenities)
    if clean_amenities:
        query_parts.append(f"including {', '.join(clean_amenities)}")

    if preferences.strip():
        query_parts.append(f"and prioritize: {preferences.strip()}")

    return ", ".join(query_parts) + "."


def build_listing_details_query(hotel_identifier: str, location: str = "") -> str:
    """Build a query for retrieving a specific property or listing."""
    hotel_identifier = hotel_identifier.strip()
    location = location.strip()
    if location:
        return (
            f"Find detailed information, policies, amenities, prices, reviews, "
            f"and booking links for {hotel_identifier} in {location}."
        )
    return (
        f"Find detailed information, policies, amenities, prices, reviews, "
        f"and booking links for {hotel_identifier}."
    )

