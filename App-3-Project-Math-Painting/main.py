from canvas import Canvas
from prompts import (
    get_color,
    get_dimensions,
    get_shape_from_name,
    get_shape_name,
    get_user_quit,
)
from shapes import InvalidShapeName

# Flusso del programma: come-funzionano-le-immagini.md §5


def main():
    while True:
        try:
            canvas = Canvas(
                get_dimensions("Enter the canvas width and height."),
                color=get_color("Enter canvas color."),
            )
        except ValueError as e:
            # Testo al posto dei numeri, valori mancanti o fuori range (§7)
            print(e)
            continue

        while True:
            try:
                shape = get_shape_from_name(get_shape_name())
                shape.draw(canvas)
            except (InvalidShapeName, ValueError) as e:
                print(e)
                continue

            if get_user_quit(
                "If you want to continue drawing shapes in this canvas press Enter otherwise quit: "
            ):
                break

        canvas.make("images_practice/canvas.png")
        if get_user_quit("Type quit to exit the program or Enter to continue: "):
            break


if __name__ == "__main__":
    main()
