import sqlite3
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from typing import Final

DATABASES_DIRECTORY: Final = Path(__file__).parent / "databases"


@contextmanager
def connect(database_file: Path) -> Generator[sqlite3.Connection]:
    """Apre una connessione SQLite valida per la durata di un blocco with.

    database_file è il nome del file dentro databases/. A fine blocco fa commit
    se è andato tutto bene, rollback se è stata sollevata un'eccezione, e chiude
    sempre la connessione. Le colonne delle righe lette si leggono per nome.

    Uso:
        with connect(Path("cinema.db")) as connection:
            row = connection.execute(sql, params).fetchone()
            price = row["price"]
    """
    connection = sqlite3.connect(DATABASES_DIRECTORY / database_file)
    connection.row_factory = sqlite3.Row
    try:
        # Il with su una Connection gestisce solo la transazione (commit o
        # rollback), non chiude la connessione: per quello serve il finally
        with connection:
            yield connection
    finally:
        connection.close()
