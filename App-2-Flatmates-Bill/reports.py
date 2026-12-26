import webbrowser
from datetime import datetime
from pathlib import Path

from fpdf.fpdf import FPDF, XPos, YPos

from flat import Bill, Flatmate


class PdfReport:
    def __init__(self, filename: str) -> None:
        self.filename = filename

    @classmethod
    def generate_filename(cls, bill_period: datetime) -> str:
        return f"{bill_period.strftime('%d%b%y')}-BillReport.pdf"

    def generate(
        self, bill: Bill, flatmates_with_pays: list[tuple[Flatmate, float]]
    ) -> None:
        pdf = FPDF(unit="pt")
        pdf.add_page()

        # Add Icon
        pdf.image("files/house.png", w=30, h=30)

        pdf.set_font(family="Times", size=24, style="B")
        # 0 = Prende tutta la lunghezza del pdf
        pdf.cell(
            w=0,
            h=80,
            text="Flatmates Bill",
            align="C",
            new_x=XPos.LEFT,
            new_y=YPos.NEXT,
        )

        pdf.set_font(family="Times", size=18, style="B")
        pdf.cell(w=150, h=50, text="Period: ")
        pdf.cell(
            w=150,
            h=50,
            text=bill.period.strftime(bill.PERIOD_FORMAT),
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
        )

        pdf.set_font(family="Times", size=14)
        for flatmate, pays in flatmates_with_pays:
            pdf.cell(w=150, h=35, text=flatmate.name)
            pdf.cell(
                w=150, h=35, text=f"{pays: .2f}", new_x=XPos.LMARGIN, new_y=YPos.NEXT
            )

        file_path_name = f"files/{self.filename}"
        pdf.output(file_path_name)

        webbrowser.open(str(Path() / file_path_name))
