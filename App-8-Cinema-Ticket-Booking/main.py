from credit_card import CreditCard
from errors import BookingError
from seat import Seat
from user import User


def main() -> None:
    """Chiede i dati di una prenotazione, la esegue e ricomincia da capo.

    Ogni BookingError (posto inesistente o occupato, carta non valida, saldo
    insufficiente) viene stampato e si passa alla prenotazione successiva.
    """
    while True:
        user = User(name=input("Your full name: "))

        try:
            seat = Seat.load(input("Preferred seat number: "))
            credit_card = CreditCard.load(
                holder=input("Card holder name: "),
                card_type=input("Your card type: "),
                number=input("Your card number: "),
                cvc=input("Your card cvc: "),
            )
            ticket = user.buy(seat=seat, credit_card=credit_card)
        except BookingError as error:
            print(error)
        else:
            # else: eseguito solo se nel try non è stata sollevata nessuna eccezione
            print(f"Ticket bought successfully: {ticket.pdf_path}")


if __name__ == "__main__":
    main()
