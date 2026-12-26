import secrets
from dataclasses import dataclass, field
from pathlib import Path
from typing import Final

from fpdf import FPDF, XPos, YPos

TICKETS_DIRECTORY: Final = Path(__file__).parent / "tickets"


@dataclass(frozen=True)
class Ticket:
    """Un biglietto acquistato. frozen=True: dopo la creazione i dati non cambiano.

    L'id si genera da solo; to_pdf() salva il biglietto in pdf_path.
    """

    user_name: str
    price: float
    seat_id: str
    # default_factory viene chiamata a ogni nuovo Ticket, quindi ogni biglietto
    # ha il suo id. secrets genera valori non prevedibili, adatti a un codice
    # che nessuno deve poter indovinare
    id: str = field(default_factory=lambda: secrets.token_hex(4))

    @property
    def pdf_path(self) -> Path:
        """Percorso del PDF del biglietto: tickets/<id>.pdf."""
        return TICKETS_DIRECTORY / f"{self.id}.pdf"

    def to_pdf(self) -> None:
        """Salva il biglietto in pdf_path come PDF di una pagina.

        La pagina ha un titolo e sotto una tabella a due colonne (etichetta,
        valore) con i dati del biglietto.
        """
        # unit="pt": larghezze e altezze delle celle sono in punti tipografici
        pdf = FPDF(orientation="portrait", unit="pt", format="A4")
        pdf.add_page()

        # w=0 -> la cella arriva fino al margine destro.
        # new_x/new_y -> dopo la cella si va a capo (margine sinistro, riga sotto)
        pdf.set_font(family="Times", style="B", size=24)
        pdf.cell(
            w=0,
            h=80,
            text="Your Digital Ticket",
            border=1,
            align="C",
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
        )

        details = {
            "Ticket ID": self.id,
            "Name": self.user_name,
            "Price": f"${self.price:.2f}",
            "Seat": self.seat_id,
        }
        for label, value in details.items():
            pdf.set_font(family="Times", style="B", size=14)
            pdf.cell(w=100, h=25, text=f"{label}:", border=1)
            pdf.set_font(family="Times", size=12)
            pdf.cell(
                w=0, h=25, text=value, border=1, new_x=XPos.LMARGIN, new_y=YPos.NEXT
            )

        TICKETS_DIRECTORY.mkdir(exist_ok=True)
        pdf.output(self.pdf_path)
