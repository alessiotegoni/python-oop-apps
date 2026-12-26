from typing import Literal, TypedDict, get_args

from canvas import Canvas, Dimensions, RGBColor

# Spiegazioni in come-funzionano-le-immagini.md
# Le forme sanno solo disegnarsi: l'input dell'utente vive in prompts.py (§6)

SHAPE = Literal["rectangle", "square"]
AVAILABLES_SHAPES: tuple[SHAPE, ...] = get_args(SHAPE)


class InvalidShapeName(Exception):
    pass


class Coordinates(TypedDict):
    x: int
    y: int


class Square:
    def __init__(self, coords: Coordinates, side: int, color: RGBColor):
        self.x, self.y = coords["x"], coords["y"]

        self.side = side
        self.color = color

    def draw(self, canvas: Canvas):
        # NumPy indicizza [righe, colonne], cioè [y, x] (§2).
        # La parte che esce dal canvas viene tagliata (§7)
        canvas.data[self.y : self.y + self.side, self.x : self.x + self.side] = (
            self.color
        )


class Rectangle:
    def __init__(self, coords: Coordinates, dms: Dimensions, color: RGBColor):
        self.x, self.y = coords["x"], coords["y"]
        self.width, self.height = dms["width"], dms["height"]

        self.color = color

    def draw(self, canvas: Canvas):
        # [y, x] come in Square.draw: l'altezza scorre sulle righe, la larghezza sulle colonne (§2)
        canvas.data[self.y : self.y + self.height, self.x : self.x + self.width] = (
            self.color
        )
