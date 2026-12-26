from typing import TypedDict

import numpy as np
from PIL import Image

# Spiegazioni in come-funzionano-le-immagini.md

# (R, G, B), ogni valore da 0 a 255 (§1)
RGBColor = tuple[int, int, int]


class Dimensions(TypedDict):
    width: int
    height: int


class Canvas:
    def __init__(self, dms: Dimensions, color: RGBColor):
        self.width, self.height = dms["width"], dms["height"]
        self.color = color

        # Array 3D (righe, colonne, canali): l'altezza va prima perché sono le righe.
        # uint8 = interi da 0 a 255, un byte per canale (§2)
        self.data = np.zeros((self.height, self.width, 3), dtype=np.uint8)

        # Broadcasting: la tupla RGB viene copiata in ogni pixel (§3)
        self.data[:] = color

    def make(self, imagepath):
        # Pillow trasforma l'array in immagine, l'estensione del file decide il formato (§4)
        img = Image.fromarray(self.data, "RGB")
        img.save(imagepath)
