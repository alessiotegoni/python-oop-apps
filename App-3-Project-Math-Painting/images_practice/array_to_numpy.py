import numpy as np
from PIL import Image

# Spiegazione passo passo: come-funzionano-le-immagini.md §3

# Array 3D pieno di zeri (nero): 5 righe (altezza), 4 colonne (larghezza),
# 3 canali (R, G, B). L'immagine esce larga 4 e alta 5 (§2, vedi image_cube_example.png)
data = np.zeros((5, 4, 3), dtype=np.uint8)

# `:` = tutti gli elementi dell'asse: ogni pixel diventa giallo
data[:] = [255, 255, 0]
# print(data)

# Righe 1 e 2 (il 3 è escluso): striscia rossa orizzontale
# data[1:3] = [255, 0, 0]
# print(data)

# Tutte le righe, colonne 1 e 2: striscia rossa verticale
data[:, 1:3] = [255, 0, 0]
print(data)


img = Image.fromarray(data, "RGB")
img.save("images_practice/array_to_numpy.png")
