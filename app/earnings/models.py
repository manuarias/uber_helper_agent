from datetime import date, datetime, time, timedelta
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class Session(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    session_date: date
    session_number: int
    start_time: time
    end_time: time
    distance_km: float
    trips: int | None
    fuel_consumption_l_100km: float
    fuel_price_per_liter: Decimal
    revenue: Decimal
    other_expenses: Decimal
    provision: Decimal
    notes: str | None
    conditions: str | None

    @property
    def hours(self) -> Decimal:
        start_datetime = datetime.combine(self.session_date, self.start_time)
        end_datetime = datetime.combine(self.session_date, self.end_time)
        # Handle case where session crosses midnight
        if end_datetime < start_datetime:
            end_datetime += timedelta(days=1)

        delta = end_datetime - start_datetime
        minutes = delta // timedelta(minutes=1)
        return Decimal(minutes) / 60

    @property
    def fuel_liters(self) -> float:
        return (self.distance_km * self.fuel_consumption_l_100km) / 100

    @property
    def fuel_cost(self) -> Decimal:
        return Decimal(str(self.fuel_liters)) * self.fuel_price_per_liter

    @property
    def total_cost(self) -> Decimal:
        return self.fuel_cost + self.other_expenses + self.provision
