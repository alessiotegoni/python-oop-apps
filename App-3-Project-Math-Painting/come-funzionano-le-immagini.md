# Come funzionano le immagini (NumPy + Pillow)

**In breve:** un'immagine digitale è una griglia di pixel, e ogni pixel è fatto di tre
numeri da 0 a 255 (rosso, verde, blu). NumPy tiene questa griglia in memoria come una
tabella di numeri che puoi modificare a blocchi. Pillow la trasforma in un file `.png`.
Disegnare un quadrato vuol dire solo scrivere lo stesso colore in un blocco di celle
della tabella.

I commenti nel codice rimandano alle sezioni di questa guida con `§1`, `§2`, ecc.

---

## §1. Cos'è un'immagine

Uno schermo o un file immagine non contiene "forme": contiene solo una griglia di
quadratini colorati, i **pixel**. Più sono piccoli e numerosi, più l'immagine sembra
continua.

Ogni pixel ha un colore ottenuto mescolando tre luci: **R**osso, **V**erde (Green),
**B**lu. Ogni luce ha un'intensità da `0` (spenta) a `255` (al massimo).

| Pixel  | R   | G   | B   |
| ------ | --- | --- | --- |
| nero   | 0   | 0   | 0   |
| bianco | 255 | 255 | 255 |
| rosso  | 255 | 0   | 0   |
| giallo | 255 | 255 | 0   |
| grigio | 128 | 128 | 128 |

Il giallo è `255, 255, 0` perché rosso + verde, mescolati come luce (non come vernice),
danno giallo.

### Perché proprio 0-255

Ogni intensità occupa **1 byte** (8 bit). Con 8 bit si scrivono 2⁸ = 256 valori diversi,
cioè da 0 a 255. Quindi un pixel pesa 3 byte.

Esempio concreto: un canvas 1000×800 in memoria pesa `800 × 1000 × 3 = 2.400.000 byte`,
circa 2,4 MB. Il file `.png` su disco sarà molto più piccolo perché PNG comprime i dati
(un canvas tutto bianco si comprime quasi a zero), ma senza perdere informazioni.

---

## §2. Come NumPy rappresenta l'immagine

In [canvas.py](canvas.py):

```python
self.data = np.zeros((self.height, self.width, 3), dtype=np.uint8)
```

- `np.zeros(forma)` crea un array (una tabella di numeri) pieno di zeri. Zero su tutti e tre
  i canali = nero.
- `dtype=np.uint8` dice che ogni cella è un *unsigned integer a 8 bit*: un numero intero
  da 0 a 255, esattamente un byte. È il tipo giusto per i colori.
- La forma `(height, width, 3)` rende l'array **tridimensionale**: ha tre *assi* (le
  "direzioni" in cui si indicizza).

| Asse | Significato | Lunghezza | Nell'immagine            |
| ---- | ----------- | --------- | ------------------------ |
| 0    | righe       | `height`  | asse **y** (verticale)   |
| 1    | colonne     | `width`   | asse **x** (orizzontale) |
| 2    | canali      | `3`       | R, G, B del pixel        |

Il modello mentale: **una tabella Excel dove ogni cella contiene tre numeri invece di uno.**

```
np.zeros((2, 3, 3))       2 righe, 3 colonne, 3 canali

           col 0        col 1        col 2
riga 0   [  0, 0, 0 ] [  0, 0, 0 ] [  0, 0, 0 ]
riga 1   [  0, 0, 0 ] [  0, 0, 0 ] [  0, 0, 0 ]
```

Come si legge:

```python
data[1, 2]      # riga 1, colonna 2           → array([0, 0, 0])  (un pixel)
data[1, 2, 0]   # riga 1, colonna 2, canale 0 → 0                 (solo il rosso)
```

### La regola da ricordare: prima la riga, poi la colonna

NumPy indicizza come una tabella: **prima la riga (y), poi la colonna (x)**. È l'opposto
di come diciamo le coordinate in matematica, `(x, y)`.

Conseguenze nel progetto:

- In `Canvas` la forma è `(self.height, self.width, 3)`: l'altezza è il numero di righe,
  quindi va per prima. Scambiandole, un canvas chiesto largo 300 e alto 200 uscirebbe
  largo 200 e alto 300.
- In `draw` si scrive `data[y, x]`, non `data[x, y]`:

  ```python
  # Rectangle.draw, in shapes.py
  canvas.data[self.y : self.y + self.height, self.x : self.x + self.width] = self.color
  ```

  Esempio: canvas largo 300 e alto 200, rettangolo in `x=250, y=10`, largo 30 e alto 20.
  Seleziona le righe 10-29 e le colonne 250-279: un rettangolo in alto a destra. Con `x` e
  `y` invertiti selezionerebbe le righe da 250 in poi, che non esistono: non verrebbe
  disegnato nulla, senza errori.

Pillow, invece, parla in `(larghezza, altezza)`:

```python
data = np.zeros((5, 4, 3), dtype=np.uint8)
data.shape                       # (5, 4, 3)  → 5 righe, 4 colonne
Image.fromarray(data).size       # (4, 5)     → larghezza 4, altezza 5
```

Stessa immagine, ordine opposto: è la causa più comune di immagini "girate".

---

## §3. Riempire e modificare l'array (slicing)

### Colorare tutto il canvas

```python
self.data[:] = color      # es. color = (255, 255, 255)
```

- `:` da solo significa **"tutti gli elementi di quell'asse"**. `data[:]` = tutte le righe
  (e, siccome gli altri assi non sono indicati, anche tutte le colonne e tutti i canali).
- A destra c'è una tupla di **3** valori, ma a sinistra ci sono `height × width × 3`
  celle. NumPy fa il **broadcasting** (ripete automaticamente il valore più piccolo per
  riempire quello più grande): confronta le forme partendo da destra, vede che il `3`
  della tupla combacia con l'asse dei canali e copia la tupla in ogni pixel.

Alternativa in un solo passo, se ti capita di vederla:
`np.full((height, width, 3), color, dtype=np.uint8)`.

### L'esempio di `images_practice/array_to_numpy.py`, passo passo

```python
data = np.zeros((5, 4, 3), dtype=np.uint8)
data[:] = [255, 255, 0]
data[:, 1:3] = [255, 0, 0]
```

**Passo 1:** `np.zeros((5, 4, 3))`: 5 righe, 4 colonne, tutto nero.

**Passo 2:** `data[:] = [255, 255, 0]`: ogni pixel diventa giallo.

**Passo 3:** `data[:, 1:3] = [255, 0, 0]`, spezzato:

| Pezzo   | Asse        | Seleziona                            |
| ------- | ----------- | ------------------------------------ |
| `:`     | 0 (righe)   | tutte le righe, da 0 a 4             |
| `1:3`   | 1 (colonne) | colonne 1 e 2 (il `3` è **escluso**) |
| (nulla) | 2 (canali)  | tutti e 3 i canali                   |

La selezione è un blocco di 5×2 pixel. Il broadcasting copia `[255, 0, 0]` in ognuno.

```
Risultato (G = giallo, R = rosso), immagine larga 4 e alta 5

         col 0  col 1  col 2  col 3
riga 0     G      R      R      G
riga 1     G      R      R      G
riga 2     G      R      R      G
riga 3     G      R      R      G
riga 4     G      R      R      G
```

Una striscia rossa **verticale**, perché hai limitato le colonne e preso tutte le righe.
Con `data[1:3]` (riga commentata nel file) avresti limitato le righe: striscia
**orizzontale**.

---

## §4. Da array a file: Pillow

In [canvas.py](canvas.py):

```python
img = Image.fromarray(self.data, "RGB")
img.save(imagepath)
```

1. `Image.fromarray(...)` legge i numeri dell'array e crea un oggetto `Image` di Pillow:
   ogni terna `[R, G, B]` diventa un pixel. `"RGB"` dice come interpretare le terne; con un
   array `uint8` a 3 canali Pillow lo capirebbe anche da solo.
2. `img.save("...png")` scrive il file. Il **formato lo decide l'estensione**: `.png` →
   PNG (compresso senza perdita), `.jpg` → JPEG (compresso con perdita, i colori pieni
   possono sbavare ai bordi).

NumPy non sa cosa sia un'immagine: tiene solo numeri. Pillow sa leggere e scrivere i
formati. Il ponte tra i due è `fromarray`.

---

## §5. Il flusso del programma

```
main.py
  │
  ├─ Canvas(dimensioni, colore)
  │     └─ crea self.data: array (height, width, 3) riempito col colore di sfondo
  │
  ├─ loop: get_shape_name() → get_shape_from_name() → Square / Rectangle   (prompts.py)
  │     └─ shape.draw(canvas)
  │           └─ scrive il colore della forma in un blocco di canvas.data
  │
  └─ canvas.make("images_practice/canvas.png")
        └─ Pillow converte canvas.data in PNG e lo salva
```

Nota di OOP: la forma **non possiede** l'immagine. Riceve il canvas e ne modifica
`canvas.data` direttamente. Tutte le forme scrivono sullo stesso array, quindi l'ordine
conta: la forma disegnata dopo copre quella disegnata prima dove si sovrappongono.

---

## §6. Come sono divisi i file

Ogni file ha un compito, e le dipendenze vanno **in una sola direzione**:

```
canvas.py  ←  shapes.py  ←  prompts.py  ←  main.py
(dati)        (forme)       (input utente)  (flusso)
```

- `shapes.py` sa solo come si disegna una forma. Non chiede nulla all'utente.
- `prompts.py` è l'unico file che usa `input()`: legge i valori e costruisce le forme
  (`get_square`, `get_rectangle`, `get_shape_from_name`).

### Perché la direzione unica conta: gli import circolari

Se due file si importano a vicenda, Python si blocca. Esempio: `prompts.py` importa da
`shapes.py` e `shapes.py` importa da `prompts.py`.

1. `main.py` esegue `from prompts import ...` → Python inizia a eseguire `prompts.py`.
2. `prompts.py` arriva a `from shapes import ...` → Python **mette in pausa** `prompts.py`
   (a metà: le sue funzioni non esistono ancora) e inizia `shapes.py`.
3. `shapes.py` arriva a `from prompts import get_color` → `prompts` è "in caricamento" ma
   mezzo vuoto → `ImportError: cannot import name 'get_color'`.

Il messaggio d'errore suggerisce di rinominare il file, ma è fuorviante: la causa è il
ciclo. La soluzione è decidere chi dipende da chi, come nello schema sopra.

---

## §7. Casi limite: cosa fa NumPy con dati strani

NumPy a volte solleva un errore, a volte **sbaglia in silenzio**. Il secondo caso è il più
pericoloso, per questo `prompts.py` controlla i valori prima di usarli.

| Situazione                         | Cosa fa NumPy                                                   | Come lo gestisce il programma                  |
| ---------------------------------- | --------------------------------------------------------------- | ---------------------------------------------- |
| colore `300,0,0`                   | `OverflowError`: 300 non sta in un `uint8`                      | `get_color` accetta solo valori 0-255          |
| colore `255,0` (2 valori)          | `ValueError`: il broadcasting non combacia con i 3 canali       | `get_color` vuole esattamente 3 valori         |
| coordinata negativa, es. `-3`      | `-3` vuol dire "3 dal fondo": spesso la selezione è vuota e **non disegna nulla** | `get_coordinates` accetta solo valori ≥ 0 |
| forma che esce dal bordo           | la **taglia** in silenzio: disegna solo la parte dentro al canvas | comportamento accettato, nessun controllo    |
| testo al posto dei numeri          | (errore di Python, non di NumPy) `ValueError` in `int()`        | come gli altri input non validi                |

Tutti gli input non validi diventano un `ValueError`. `main.py` lo cattura, stampa il
messaggio e richiede i dati, invece di chiudere il programma.
