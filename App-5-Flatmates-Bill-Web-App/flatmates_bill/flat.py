import calendar
from datetime import datetime


class Bill:
    PERIOD_FORMAT = "%d %B %Y"

    def __init__(self, amount: float, period: datetime) -> None:
        self.amount = amount
        self.period = period


class Flatmate:
    def __init__(self, name: str, days_in_house: int) -> None:
        self.name = name
        self.days_in_house = days_in_house

    def __repr__(self) -> str:
        return f"{self.name} stays {self.days_in_house} days in home"

    @classmethod
    def from_input(cls, input: str, bill_period: datetime) -> list[Flatmate]:
        raw_flatmates = [
            tuple(raw_flatmate.split(" ")) for raw_flatmate in input.split(",")
        ]

        all_flatmates = {
            Flatmate(name, int(days_in_house)) for name, days_in_house in raw_flatmates
        }

        valid_flatmates = {
            flatmate
            for flatmate in all_flatmates
            if flatmate.days_in_house
            <= calendar.monthrange(bill_period.year, bill_period.month)[1]
        }
        invalid_flatmates = all_flatmates - valid_flatmates

        if invalid_flatmates:
            print(
                "\nThe following flatmates have't been added because their days spent in house exceed the number of days of the billing period month: "
            )
            for invalid_flatmate in all_flatmates - valid_flatmates:
                print(f"{invalid_flatmate.name}: {invalid_flatmate.days_in_house}")

        return list(valid_flatmates)

    def pays(self, bill: Bill, flatmates: list[Flatmate]) -> float:
        weight = self.days_in_house / sum(
            flatmate.days_in_house for flatmate in flatmates
        )
        return bill.amount * weight
