from credit_card import CreditCard
from seat import Seat
from ticket import Ticket


class User:
    """Il cliente che compra il biglietto."""

    def __init__(self, name: str) -> None:
        self.name = name

    def buy(self, seat: Seat, credit_card: CreditCard) -> Ticket:
        """Occupa il posto, lo paga con la carta e salva il biglietto in PDF.

        L'ordine conta: prima si occupa il posto e poi si paga, così un posto
        già preso non viene mai pagato. Se il pagamento fallisce il posto torna
        libero, così non resta occupato senza essere stato pagato.

        Raises:
            SeatNotFreeError: il posto è già occupato (non viene addebitato nulla).
            InsufficientBalanceError: saldo insufficiente (il posto torna libero).
        """
        price = seat.get_price()
        seat.occupy()

        try:
            credit_card.charge(price)
        except Exception:
            # Qualunque errore del pagamento (saldo insufficiente, ma anche un
            # errore del database) deve liberare il posto. raise senza argomenti
            # rilancia la stessa eccezione a chi ha chiamato buy
            seat.release()
            raise

        ticket = Ticket(user_name=self.name, price=price, seat_id=seat.id)
        ticket.to_pdf()
        return ticket
