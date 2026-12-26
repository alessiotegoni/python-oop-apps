from canvas import Dimensions, RGBColor
from shapes import (
    AVAILABLES_SHAPES,
    SHAPE,
    Coordinates,
    InvalidShapeName,
    Rectangle,
    Square,
)

# Spiegazioni in come-funzionano-le-immagini.md
# Unico modulo che parla con l'utente: importa da shapes.py, mai il contrario (§6).
# Gli input non validi sollevano ValueError, gestito in main.py (§7)


def get_user_quit(prompt: str):
    return input(prompt) == "quit"


def get_coordinates(prompt: str) -> Coordinates:
    prompt += " Separated by comma. E.g 30,20: "
    x, y = (int(value) for value in input(prompt).split(","))

    # In NumPy un indice negativo conta dal fondo: la forma sparirebbe (§7)
    if x < 0 or y < 0:
        raise ValueError("Coordinates must be zero or positive")

    return {"x": x, "y": y}


def get_dimensions(prompt: str) -> Dimensions:
    prompt += " Separated by comma. E.g 300,400: "
    width, height = (int(value) for value in input(prompt).split(","))

    if width <= 0 or height <= 0:
        raise ValueError("Width and height must be positive")

    return {"width": width, "height": height}


def get_side(prompt: str):
    side = int(input(prompt))

    if side <= 0:
        raise ValueError("Side must be positive")

    return side


def get_color(prompt: str) -> RGBColor:
    prompt += " Separated by comma. E.g 255,100,100: "
    # Esattamente 3 valori, ognuno deve stare in un uint8 (§7)
    red, green, blue = (int(value) for value in input(prompt).split(","))

    if not all(0 <= value <= 255 for value in (red, green, blue)):
        raise ValueError("Each color value must be between 0 and 255")

    return red, green, blue


def get_shape_name() -> SHAPE:
    user_choice = input(
        f"What do you like to draw? ({', '.join(AVAILABLES_SHAPES)}): "
    )
    if user_choice not in AVAILABLES_SHAPES:
        raise InvalidShapeName(f"{user_choice} is not a valid shape")

    return user_choice


def get_square():
    return Square(
        get_coordinates("Enter the square x and y."),
        side=get_side("Enter the square side: "),
        color=get_color("Enter square color."),
    )


def get_rectangle():
    return Rectangle(
        get_coordinates("Enter the rectangle x and y."),
        get_dimensions("Enter the rectangle width and height."),
        color=get_color("Enter rectangle color."),
    )


def get_shape_from_name(shape_name: SHAPE):
    match shape_name:
        case "rectangle":
            return get_rectangle()
        case "square":
            return get_square()
