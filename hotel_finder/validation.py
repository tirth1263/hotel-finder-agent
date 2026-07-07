from __future__ import annotations

from datetime import date, datetime
from typing import Any


ValidationResult = tuple[bool, str]


def _to_date(value: Any) -> date | None:
    if value in (None, ""):
        return None
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        return datetime.strptime(value, "%Y-%m-%d").date()
    raise TypeError(f"Unsupported date value: {value!r}")


def validate_location(location: str) -> ValidationResult:
    cleaned = (location or "").strip()
    if not cleaned:
        return False, "Location is required."
    if len(cleaned) < 2:
        return False, "Location must contain at least 2 characters."
    return True, "Location is valid."


def validate_date_range(
    checkin: Any,
    checkout: Any,
    *,
    today: date | None = None,
) -> ValidationResult:
    today = today or date.today()
    try:
        checkin_date = _to_date(checkin)
        checkout_date = _to_date(checkout)
    except (TypeError, ValueError):
        return False, "Dates must use the YYYY-MM-DD format."

    if not checkin_date and not checkout_date:
        return True, "Date range is optional."
    if not checkin_date or not checkout_date:
        return False, "Both check-in and check-out dates are required."
    if checkin_date < today:
        return False, "Check-in date cannot be in the past."
    if checkout_date <= checkin_date:
        return False, "Check-out date must be after check-in date."
    return True, "Date range is valid."


def validate_price_range(
    price_min: int | None,
    price_max: int | None,
) -> ValidationResult:
    if price_min is None and price_max is None:
        return True, "Price range is optional."
    if price_min is not None and price_min < 0:
        return False, "Minimum price cannot be negative."
    if price_max is not None and price_max < 0:
        return False, "Maximum price cannot be negative."
    if price_min is not None and price_max is not None and price_min > price_max:
        return False, "Minimum price must be less than or equal to maximum price."
    return True, "Price range is valid."


def validate_guest_counts(params: dict[str, Any]) -> ValidationResult:
    adults = int(params.get("adults", 1) or 0)
    if adults < 1:
        return False, "At least 1 adult is required."

    for key in ("children", "infants", "pets"):
        value = int(params.get(key, 0) or 0)
        if value < 0:
            return False, f"{key.title()} cannot be negative."

    return True, "Guest counts are valid."


def validate_search_params(
    params: dict[str, Any],
    search_mode: str,
    *,
    today: date | None = None,
) -> ValidationResult:
    """Validate query parameters before invoking external MCP and AI services."""
    if search_mode == "Listing Details":
        identifier = (params.get("hotel_identifier") or "").strip()
        if not identifier:
            return False, "Hotel ID or name is required."
        return True, "Listing details parameters are valid."

    location_ok, location_message = validate_location(str(params.get("location", "")))
    if not location_ok:
        return location_ok, location_message

    if search_mode == "Advanced Search":
        checks = [
            validate_date_range(
                params.get("checkin"),
                params.get("checkout"),
                today=today,
            ),
            validate_guest_counts(params),
            validate_price_range(params.get("price_min"), params.get("price_max")),
        ]
        for ok, message in checks:
            if not ok:
                return ok, message

    return True, f"{search_mode} parameters are valid."

