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


def test_net_income():
    session = make_session(
        distance_km=77.5,
        fuel_consumption_l_100km=9.7,
        fuel_price_per_liter=Decimal("2225.0"),
        other_expenses=Decimal("300.0"),
        provision=Decimal("500.0"),
        revenue=Decimal("30000.0"),
    )

    assert session.net_income == Decimal("12473.56250")


def test_net_income_negative_result():
    session = make_session(
        distance_km=200.5,
        fuel_consumption_l_100km=9.7,
        fuel_price_per_liter=Decimal("2225.0"),
        other_expenses=Decimal("300.0"),
        provision=Decimal("500.0"),
        revenue=Decimal("30000.0"),
    )

    assert session.net_income == Decimal("-14072.91250")


def test_net_income_per_hour():
    session = make_session(
        distance_km=77.5,
        fuel_consumption_l_100km=9.7,
        fuel_price_per_liter=Decimal("2225.0"),
        other_expenses=Decimal("300.0"),
        provision=Decimal("500.0"),
        revenue=Decimal("30000.0"),
    )

    assert session.net_income_per_hour == Decimal("3563.87500")


def test_net_income_per_hour_zero_hours():
    session = make_session(
        distance_km=77.5,
        fuel_consumption_l_100km=9.7,
        fuel_price_per_liter=Decimal("2225.0"),
        other_expenses=Decimal("300.0"),
        provision=Decimal("500.0"),
        revenue=Decimal("30000.0"),
        start_time=time(18, 0),
        end_time=time(18, 0),
    )

    assert session.net_income_per_hour is None


def test_net_income_per_km():
    session = make_session(
        distance_km=77.5,
        fuel_consumption_l_100km=9.7,
        fuel_price_per_liter=Decimal("2225.0"),
        other_expenses=Decimal("300.0"),
        provision=Decimal("500.0"),
        revenue=Decimal("30000.0"),
    )

    assert session.net_income_per_km == Decimal("160.9491935483870967741935484")


def test_net_income_per_km_zero_distance():
    session = make_session(
        distance_km=0.0,
        fuel_consumption_l_100km=9.7,
        fuel_price_per_liter=Decimal("2225.0"),
        other_expenses=Decimal("300.0"),
        provision=Decimal("500.0"),
        revenue=Decimal("30000.0"),
    )

    assert session.net_income_per_km == None


def test_revenue_per_trip():
    session = make_session(
        distance_km=77.5,
        fuel_consumption_l_100km=9.7,
        fuel_price_per_liter=Decimal("2225.0"),
        other_expenses=Decimal("300.0"),
        provision=Decimal("500.0"),
        revenue=Decimal("30000.0"),
        trips=5,
    )

    assert session.revenue_per_trip == Decimal("6000.0")


def test_revenue_per_trip_without_trips():
    session = make_session(
        distance_km=77.5,
        fuel_consumption_l_100km=9.7,
        fuel_price_per_liter=Decimal("2225.0"),
        other_expenses=Decimal("300.0"),
        provision=Decimal("500.0"),
        revenue=Decimal("30000.0"),
        trips=None,
    )

    assert session.revenue_per_trip is None


def test_revenue_per_trip_zero_trips():
    session = make_session(
        distance_km=77.5,
        fuel_consumption_l_100km=9.7,
        fuel_price_per_liter=Decimal("2225.0"),
        other_expenses=Decimal("300.0"),
        provision=Decimal("500.0"),
        revenue=Decimal("30000.0"),
        trips=0,
    )

    assert session.revenue_per_trip is None


def test_trips_per_hour():
    session = make_session(
        distance_km=77.5,
        fuel_consumption_l_100km=9.7,
        fuel_price_per_liter=Decimal("2225.0"),
        other_expenses=Decimal("300.0"),
        provision=Decimal("500.0"),
        revenue=Decimal("30000.0"),
        trips=10,
    )

    assert session.trips_per_hour == Decimal("2.857142857142857142857142857")


def test_trips_per_hour_zero_hours():
    session = make_session(
        distance_km=77.5,
        fuel_consumption_l_100km=9.7,
        fuel_price_per_liter=Decimal("2225.0"),
        other_expenses=Decimal("300.0"),
        provision=Decimal("500.0"),
        revenue=Decimal("30000.0"),
        trips=10,
        start_time=time(18, 0),
        end_time=time(18, 0),
    )

    assert session.trips_per_hour is None


def test_trips_per_hour_zero_trips():
    session = make_session(
        distance_km=77.5,
        fuel_consumption_l_100km=9.7,
        fuel_price_per_liter=Decimal("2225.0"),
        other_expenses=Decimal("300.0"),
        provision=Decimal("500.0"),
        revenue=Decimal("30000.0"),
        trips=None,
    )

    assert session.trips_per_hour is None
