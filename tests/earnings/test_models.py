from datetime import date, time
from decimal import Decimal

from pydantic import ValidationError
from pytest import raises

from app.earnings.models import Session


def make_session(**overrides: object) -> Session:
    base: dict[str, object] = {
        "session_date": date(2026, 1, 5),
        "session_number": 1,
        "start_time": time(18, 0),
        "end_time": time(21, 30),
        "distance_km": 50.0,
        "trips": 10,
        "fuel_consumption_l_100km": 10.0,
        "fuel_price_per_liter": Decimal(1000),
        "revenue": Decimal(3000),
        "other_expenses": Decimal(0),
        "provision": Decimal(0),
        "notes": None,
        "conditions": None,
    }
    base.update(overrides)
    return Session.model_validate(base)


def test_hours_normal_session():
    session = make_session()
    assert session.hours == Decimal("3.5")


def test_hours_session_crossing_midnight():
    session = make_session(start_time=time(23, 30), end_time=time(2, 45))
    assert session.hours == Decimal("3.25")


def test_session_reject_unknown_fields():
    with raises(ValidationError):
        make_session(extra_field="x")


def test_fuel_liters():
    session = make_session(distance_km=50.0, fuel_consumption_l_100km=10.0)
    assert session.fuel_liters == 5.0


def test_fuel_cost():
    session = make_session(
        distance_km=50.0,
        fuel_consumption_l_100km=10.3,
        fuel_price_per_liter=Decimal("2225.0"),
    )
    assert session.fuel_cost == Decimal("11458.75")


def test_total_cost():
    session = make_session(
        distance_km=77.5,
        fuel_consumption_l_100km=9.7,
        fuel_price_per_liter=Decimal("2225.0"),
        other_expenses=Decimal("300.0"),
        provision=Decimal("500.0"),
    )

    assert session.total_cost == Decimal("17526.43750")
