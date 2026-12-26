from pathlib import Path
from typing import Final, Self

from db import connect
from errors import BookingError

DATABASE_FILE: Final = Path("banking.db")


class InvalidCreditCardError(BookingError):
    """Numero e CVC non corrispondono a nessuna carta della tabella Card."""


class InsufficientBalanceError(BookingError):
    """Il saldo della carta non basta a pagare l'importo richiesto."""


class CreditCard:
    """Una carta di pagamento, salvata nella tabella Card di banking.db.

    Si crea con CreditCard.load(...), che controlla che numero e CVC
    corrispondano a una carta esistente. Numero e CVC sono stringhe perché sono
    codici, non quantità: come int, un CVC "012" perderebbe lo zero iniziale.
    """

    def __init__(self, *, card_type: str, number: str, cvc: str, holder: str) -> None:
        self.type = card_type
        self.number = number
        self.cvc = cvc
        self.holder = holder

    @classmethod
    def load(cls, *, card_type: str, number: str, cvc: str, holder: str) -> Self:
        """Restituisce la carta con questi dati.

        Raises:
            InvalidCreditCardError: numero e CVC non corrispondono a nessuna carta.
        """
        sql = "SELECT 1 FROM Card WHERE number = ? AND cvc = ?"

        with connect(DATABASE_FILE) as connection:
            row = connection.execute(sql, (number, cvc)).fetchone()

        if row is None:
            raise InvalidCreditCardError("Invalid card number or CVC")

        return cls(card_type=card_type, number=number, cvc=cvc, holder=holder)

    def charge(self, amount: float) -> None:
        """Scala amount dal saldo della carta.

        Controllo del saldo e addebito sono una sola query (UPDATE ... AND
        balance >= :amount): due pagamenti contemporanei non possono spendere
        gli stessi soldi.

        Raises:
            InsufficientBalanceError: il saldo è minore di amount.
        """
        # Segnaposto con nome (:amount) invece di "?": amount compare due volte
        sql = """
            UPDATE Card SET balance = balance - :amount
            WHERE number = :number AND cvc = :cvc AND balance >= :amount
        """
        params = {"amount": amount, "number": self.number, "cvc": self.cvc}

        with connect(DATABASE_FILE) as connection:
            updated_rows = connection.execute(sql, params).rowcount

        if updated_rows == 0:
            raise InsufficientBalanceError(f"Insufficient balance to pay ${amount:.2f}")
