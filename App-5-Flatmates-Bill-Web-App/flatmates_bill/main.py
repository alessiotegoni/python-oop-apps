from datetime import datetime

from flat import Bill, Flatmate
from reports import PdfReport


def main():
    while True:
        bill = Bill(
            amount=float(input("Enter the bill amount: ")),
            period=datetime.strptime(
                input("What is the bill period? E.g. 18 December 2026: "),
                Bill.PERIOD_FORMAT,
            ).astimezone(),
        )
        flatmates = Flatmate.from_input(
            input=input(
                "Enter all flatmates (you included) and the days stayed in the house separated by space. E.g Carlo 20,Maria 30: "
            ),
            bill_period=bill.period,
        )

        flatmates_with_pays = [
            (flatmate, flatmate.pays(bill, flatmates)) for flatmate in flatmates
        ]

        report = PdfReport(PdfReport.generate_filename(bill.period))
        report.generate(bill, flatmates_with_pays)

        print("\nValid flatmates pays")
        for flatmate, flatmate_pays in flatmates_with_pays:
            print(f"{flatmate.name} pays: {flatmate_pays: .2f}")

        break


if __name__ == "__main__":
    main()
