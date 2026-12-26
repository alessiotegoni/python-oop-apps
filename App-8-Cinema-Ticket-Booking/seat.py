from pathlib import Path
from typing import Final, Self

from db import connect
from errors import BookingError

DATABASE_FILE: Final = Path("cinema.db")


class SeatNotFoundError(BookingError):
    """Il posto richiesto non esiste nella tabella Seat."""


class SeatNotFreeError(BookingError):
    """Il posto richiesto è già occupato."""


class Seat:
    """Un posto della sala, salvato nella tabella Seat di cinema.db.

    Si crea con Seat.load(seat_id), che controlla che il posto esista.
    Prezzo e stato (libero o occupato) non restano in memoria: si leggono dal
    database a ogni chiamata, così sono sempre aggiornati.
    """

    def __init__(self, seat_id: str) -> None:
        self.id = seat_id

    @classmethod
    def load(cls, seat_id: str) -> Self:
        """Restituisce il posto con questo id.

        Raises:
            SeatNotFoundError: nessun posto con questo id.
        """
        sql = "SELECT 1 FROM Seat WHERE seat_id = ?"

        with connect(DATABASE_FILE) as connection:
            row = connection.execute(sql, (seat_id,)).fetchone()

        if row is None:
            raise SeatNotFoundError(f"Seat {seat_id} doesn't exist")

        return cls(seat_id)

    def get_price(self) -> float:
        """Legge il prezzo del posto dal database."""
        sql = "SELECT price FROM Seat WHERE seat_id = ?"

        with connect(DATABASE_FILE) as connection:
            row = connection.execute(sql, (self.id,)).fetchone()

        return row["price"]

    def occupy(self) -> None:
        """Segna il posto come occupato.

        Controllo e modifica sono una sola query (UPDATE ... AND taken = 0): se
        due prenotazioni arrivano insieme, solo una trova il posto libero.

        Raises:
            SeatNotFreeError: il posto era già occupato.
        """
        sql = "UPDATE Seat SET taken = 1 WHERE seat_id = ? AND taken = 0"

        with connect(DATABASE_FILE) as connection:
            updated_rows = connection.execute(sql, (self.id,)).rowcount

        if updated_rows == 0:
            raise SeatNotFreeError(f"Seat {self.id} is already occupied")

    def release(self) -> None:
        """Segna di nuovo il posto come libero: annulla occupy()."""
        sql = "UPDATE Seat SET taken = 0 WHERE seat_id = ?"

        with connect(DATABASE_FILE) as connection:
            connection.execute(sql, (self.id,))
