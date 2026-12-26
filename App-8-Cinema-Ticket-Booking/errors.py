class BookingError(Exception):
    """Errore che impedisce una prenotazione: posto, carta o pagamento non validi.

    È la classe base delle eccezioni del progetto: catturando BookingError si
    gestiscono tutte insieme (vedi main.py).
    """
