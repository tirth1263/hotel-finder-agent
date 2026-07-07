from datetime import date

from hotel_finder.validation import (
    validate_date_range,
    validate_price_range,
    validate_search_params,
)


def test_validate_date_range_rejects_checkout_before_checkin() -> None:
    ok, message = validate_date_range(
        "2026-09-10",
        "2026-09-09",
        today=date(2026, 7, 7),
    )
    assert not ok
    assert "after check-in" in message


def test_validate_price_range_rejects_inverted_bounds() -> None:
    ok, message = validate_price_range(500, 100)
    assert not ok
    assert "Minimum price" in message


def test_validate_advanced_search_params_accepts_valid_payload() -> None:
    ok, message = validate_search_params(
        {
            "location": "San Francisco",
            "checkin": "2026-09-01",
            "checkout": "2026-09-04",
            "adults": 2,
            "children": 0,
            "infants": 0,
            "pets": 0,
            "price_min": 100,
            "price_max": 400,
        },
        "Advanced Search",
        today=date(2026, 7, 7),
    )
    assert ok
    assert "valid" in message


def test_validate_listing_details_requires_identifier() -> None:
    ok, message = validate_search_params({"hotel_identifier": ""}, "Listing Details")
    assert not ok
    assert "Hotel ID or name" in message

