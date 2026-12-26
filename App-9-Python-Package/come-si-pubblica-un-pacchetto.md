# Come si pubblica un pacchetto Python (con uv)

**In breve:** pubblicare un pacchetto vuol dire trasformare il codice in un file
installabile (il _wheel_) e caricarlo su **PyPI**, il registro pubblico da cui `pip` e
`uv` scaricano le librerie. Tutta la configurazione sta in `pyproject.toml`. Con uv il
flusso è: `uv build` per costruire i file, `uv publish` per caricarli, poi una prova di
installazione.

Questo progetto è pronto per essere pubblicato ma non è pubblicato: gli step di §8
restano come riferimento.

---

## §1. Chi fa cosa

| Pezzo                       | Cos'è                                                                  | In JavaScript                                 |
| --------------------------- | ---------------------------------------------------------------------- | --------------------------------------------- |
| **PyPI** (pypi.org)         | Il registro pubblico: il magazzino dei pacchetti                       | registro npm                                  |
| **TestPyPI** (test.pypi.org) | Copia di prova di PyPI, con account separati                          | non esiste                                    |
| **pip / uv**                | Gli installer: scaricano da PyPI e installano                          | `npm` / `pnpm`                                |
| **`pyproject.toml`**        | Nome, versione, dipendenze e come costruire il pacchetto               | `package.json`                                |
| **`uv.lock`**               | Versioni esatte per sviluppare. **Non viene pubblicato**               | `package-lock.json`                           |
| **build backend**           | La libreria che legge `pyproject.toml` e produce i file. Qui `uv_build` | nessuno: npm pubblica la cartella così com'è |
| **`uv publish`**            | Carica i file su PyPI (prima si usava `twine`)                         | `npm publish`                                 |

uv **non ha un registro suo**: pubblica su PyPI, oppure su qualunque registro compatibile
(TestPyPI, registri privati aziendali). Il formato dei file è uno standard, quindi un
pacchetto pubblicato con uv si installa con pip, e viceversa.

---

## §2. Nome del pacchetto e nome di import

Sono due nomi diversi:

|                                              | Valore            | Dove si decide                                 |
| -------------------------------------------- | ----------------- | ---------------------------------------------- |
| Nome di distribuzione (quello che installi)  | `sunnyday-tegoni` | `name` in `pyproject.toml`                     |
| Nome di import (quello che scrivi nel codice) | `sunnyday`        | cartella `src/sunnyday/` e `module-name`       |

```bash
pip install sunnyday-tegoni
```

```python
import sunnyday
```

Capita anche con librerie famose: `pip install pillow` → `import PIL`,
`pip install beautifulsoup4` → `import bs4`.

Il nome di distribuzione deve essere **unico su tutto PyPI** (`sunnyday` era già preso).
Se `https://pypi.org/project/<nome>/` risponde 404, il nome è libero. PyPI ignora
maiuscole e la differenza tra `-`, `_` e `.`: `Sunny_Day` e `sunny-day` sono lo stesso
nome.

---

## §3. Cosa finisce su PyPI: wheel e sdist

`uv build` crea due file in `dist/`:

```
dist/
├── sunnyday_tegoni-0.1.0-py3-none-any.whl   ← wheel
└── sunnyday_tegoni-0.1.0.tar.gz             ← sdist (source distribution)
```

**Il wheel** è uno zip pronto da copiare in `site-packages` (la cartella dove vivono i
pacchetti installati). È il file che pip e uv scaricano quasi sempre. Il nome si legge
così:

```
sunnyday_tegoni   0.1.0      py3        none   any
nome              versione   Python 3   ABI    qualsiasi sistema operativo
```

`py3-none-any` vuol dire "puro Python, funziona ovunque". Una libreria con codice C (come
NumPy) pubblica invece un wheel per ogni combinazione di sistema operativo e versione di
Python.

Contenuto reale del wheel di questo progetto:

```
sunnyday/__init__.py
sunnyday/_weather.py
sunnyday/py.typed
sunnyday_tegoni-0.1.0.dist-info/METADATA          ← nome, versione, dipendenze, README
sunnyday_tegoni-0.1.0.dist-info/licenses/LICENSE
sunnyday_tegoni-0.1.0.dist-info/WHEEL, RECORD     ← dati tecnici per l'installer
```

Nota cosa **manca**: `.venv`, `uv.lock`, `.python-version`, questo file. Nel wheel va solo
il codice del pacchetto più i metadati.

**L'sdist** contiene i sorgenti e il `pyproject.toml`. L'installer lo usa solo se non
trova un wheel compatibile, e in quel caso deve costruire il wheel da solo.

---

## §4. `pyproject.toml` campo per campo

| Campo                                 | Valore             | Perché                                                                        |
| ------------------------------------- | ------------------ | ----------------------------------------------------------------------------- |
| `name`                                | `sunnyday-tegoni`  | nome unico su PyPI (§2)                                                       |
| `version`                             | `0.1.0`            | vedi §6                                                                       |
| `readme`                              | `README.md`        | diventa la pagina del pacchetto su PyPI                                       |
| `license`, `license-files`            | `MIT`, `LICENSE`   | cosa può fare chi usa il codice; il file finisce nel wheel                    |
| `requires-python`                     | `>=3.10`           | pip e uv non installano il pacchetto su versioni di Python più vecchie        |
| `dependencies`                        | `requests>=2.31`   | installate in automatico insieme al pacchetto                                 |
| `classifiers`, `keywords`             |                    | etichette per la ricerca su PyPI, non cambiano il comportamento               |
| `[build-system]`                      | `uv_build`         | chi costruisce il pacchetto. **Senza questa sezione non si può pubblicare**   |
| `[tool.uv.build-backend] module-name` | `sunnyday`         | serve perché il nome di import è diverso da quello di distribuzione           |
| `[[tool.uv.index]]` `testpypi`        |                    | abilita `uv publish --index testpypi`                                         |

### Libreria e applicazione: vincoli diversi

`uv.lock` non viene pubblicato. Chi installa la tua libreria la mette insieme alle sue
altre dipendenze, e l'installer deve trovare **una sola** versione di `requests` che vada
bene a tutti:

```
sunnyday-tegoni chiede    requests>=2.34.2
un altro pacchetto chiede requests<2.33
→ nessuna versione va bene a entrambi: installazione fallita
```

Per questo una **libreria** chiede il minimo indispensabile (`>=2.31`), mentre
un'**applicazione** blocca le versioni esatte con il lock file. Vale anche per
`requires-python`: `>=3.14` escluderebbe chiunque usi Python dalla 3.10 alla 3.13.

---

## §5. La struttura dentro il pacchetto

```
src/
└── sunnyday/          ← il pacchetto: `import sunnyday`
    ├── __init__.py    ← la vetrina: decide cosa trova l'utente in `sunnyday.`
    ├── _weather.py    ← il codice vero (il trattino basso vuol dire "interno")
    └── py.typed       ← file vuoto: "questo pacchetto ha tipi affidabili"
```

**Perché `src/`:** Python trova il pacchetto solo se è installato, non perché la cartella
sta sul tuo disco. Così provi sempre il pacchetto come lo vedrà l'utente.

### Ogni modulo è un dizionario

Dietro ogni modulo c'è un dizionario `nome → oggetto` (il _namespace_). Ogni `import`,
`class` o `def` aggiunge una chiave, e `modulo.nome` cerca in quel dizionario. Contenuto
reale del pacchetto installato:

```
sunnyday                         (__init__.py)
├── CityQuery    ┐
├── CoordsQuery  ├ copiati da __init__.py
├── Weather      ┘
└── _weather ────────► sunnyday._weather     (_weather.py)
                       ├── dataclass         ← from dataclasses import dataclass
                       ├── Any, Final        ← from typing import Any, Final
                       ├── requests          ← import requests
                       ├── CityQuery, CoordsQuery, Weather
                       └── _PRIVATE_TOKEN
```

Python non ha un vero "privato": `sunnyday._weather.requests` funziona davvero. Cosa è
pubblico lo stabiliscono tre convenzioni, che editor e type checker rispettano.

### `__init__.py`: la vetrina

```python
from ._weather import CityQuery, CoordsQuery, Weather
```

Quando l'utente scrive `from sunnyday import Weather`:

1. Python trova la cartella `sunnyday` tra i pacchetti installati ed esegue `__init__.py`;
2. la riga sopra carica `_weather.py`, che esegue `import requests` e definisce le classi;
3. le tre classi vengono copiate nel dizionario di `sunnyday`;
4. Python restituisce `Weather` da quel dizionario.

Il punto in `._weather` vuol dire "questo pacchetto". Serve perché gli import non partono
dalla cartella del file: `import X` cerca sempre tra i pacchetti installati. Dentro
`__init__.py` non si può scrivere `from sunnyday import Weather`: chiederesti `Weather` al
pacchetto mentre si sta ancora caricando, e ottieni `ImportError`.

Senza vetrina l'utente dovrebbe importare da `sunnyday._weather`, e il suo codice si
romperebbe il giorno in cui rinomini il file.

### `__all__`: la lista dei nomi pubblici

```python
__all__ = ["CityQuery", "CoordsQuery", "Weather"]
```

- `from sunnyday import *` importa solo questi nomi.
- Per Pyright (il motore di Pylance), in un pacchetto con `py.typed` un nome importato è
  privato per default, e `__all__` lo rende pubblico. Senza `__all__`, chi scrive
  `from sunnyday import Weather` riceve `"Weather" non è esportato dal modulo "sunnyday"`.

### `py.typed`: l'interruttore dei tipi

È vuoto perché conta solo che esista (PEP 561). Dice agli strumenti: "usa i type hint di
questo pacchetto e applica le regole su cosa è pubblico". Senza:

- mypy ignora i tuoi tipi (`missing library stubs or py.typed marker`);
- Pylance tratta come pubblico ogni nome del modulo, compresi gli import.

### Risultato: cosa suggerisce l'autocompletamento

Verificato interrogando il language server di Pyright, come fa VS Code:

| Scrivi               | Senza `py.typed`                                   | Con `py.typed` (com'è ora)                             |
| -------------------- | -------------------------------------------------- | ------------------------------------------------------ |
| `sunnyday.`          | `CityQuery`, `CoordsQuery`, `Weather`, `_weather`  | uguale                                                 |
| `sunnyday._weather.` | anche **`requests`, `dataclass`, `Any`, `Final`**  | solo `CityQuery`, `CoordsQuery`, `Weather`, `_PRIVATE_TOKEN` |

- Al livello `sunnyday.` protegge l'**import esplicito** in `__init__.py`.
- Al livello dei moduli interni protegge **`py.typed`**.
- `_weather` e `_PRIVATE_TOKEN` compaiono comunque: il trattino basso avvisa chi legge, non
  blocca niente.

### L'errore classico: `import *` senza `__all__`

Il `__init__.py` di JustPy contiene `from .justpy import *`, e `justpy.py` importa decine
di moduli senza definire `__all__`. Un `import *` senza `__all__` copia **tutti** i nomi
che non iniziano con `_`, moduli importati compresi:

```python
# core.py
import asyncio
import json
from dataclasses import dataclass

class Weather: ...

# __init__.py
from .core import *

# nomi nel pacchetto:
# ['core', 'asyncio', 'json', 'dataclass', 'Weather']
```

Per evitarlo: import espliciti in `__init__.py` (oppure `__all__` nei moduli) e `py.typed`.

---

## §6. Versioni

Formato `MAJOR.MINOR.PATCH`:

| Cambio          | Quando                                              | Comando                   |
| --------------- | --------------------------------------------------- | ------------------------- |
| `0.1.0 → 0.1.1` | correzione di un bug                                | `uv version --bump patch` |
| `0.1.0 → 0.2.0` | funzione nuova, il codice di chi la usa non si rompe | `uv version --bump minor` |
| `0.1.0 → 1.0.0` | modifica che rompe il codice di chi usa la libreria | `uv version --bump major` |

**Una versione pubblicata su PyPI non si può mai sostituire**, nemmeno cancellandola. Se
pubblichi un errore, esci con una versione nuova. Per segnalare una versione rotta si usa
lo **yank** (dal sito di PyPI): resta scaricabile da chi la chiede esplicitamente con
`==`, ma l'installer non la sceglie più da solo.

---

## §7. Autenticazione

PyPI non accetta più username e password per caricare pacchetti, e la 2FA è
obbligatoria. Restano due modi:

- **API token:** una chiave creata su pypi.org (Account settings > API tokens) da passare
  a `uv publish`. Può valere per tutto l'account o per un solo progetto. Il primo upload
  richiede un token di account, perché il progetto non esiste ancora. Dopo conviene
  sostituirlo con uno limitato al progetto: se viene rubato, il danno resta circoscritto.
- **Trusted Publishing:** dici a PyPI "fidati di questo workflow GitHub Actions di questo
  repo". Al momento della pubblicazione GitHub dimostra la sua identità con un token
  temporaneo, e `uv publish` non ha bisogno di segreti. È il metodo consigliato quando il
  codice sta su GitHub, e funziona anche per il primo upload.

---

## §8. Gli step con uv

**0. Account.** Uno su pypi.org e uno su test.pypi.org (sono separati), entrambi con 2FA.

**1. Nome.** Controlla che `https://pypi.org/project/<nome>/` risponda 404 (§2).

**2. Versione.** Per il primo upload va bene `0.1.0`. Ogni upload successivo vuole un
numero nuovo (§6):

```powershell
uv version --bump patch
```

**3. Build.** Crea wheel e sdist in `dist/`. `--clear` cancella prima i file vecchi:
`uv publish` carica tutto quello che trova in `dist/`.

```powershell
uv build --clear
```

**4. Prova in locale.** Installa il wheel in un ambiente usa e getta (`--isolated`),
ignorando il progetto corrente (`--no-project`):

```powershell
uv run --isolated --no-project --with ./dist/sunnyday_tegoni-0.1.0-py3-none-any.whl -- python -c "from sunnyday import Weather; print(Weather)"
```

**5. TestPyPI.** Prova generale: un errore qui non consuma il nome né la versione su PyPI.
Crea un token su test.pypi.org e lancia:

```powershell
$env:UV_PUBLISH_TOKEN = "pypi-..."
uv publish --index testpypi
```

Il token nella variabile d'ambiente non finisce nella cronologia della shell. Poi prova a
installare dal registro di prova (`unsafe-best-match` serve a prendere `requests` dal PyPI
vero, perché su TestPyPI può mancare):

```powershell
uv run --isolated --no-project --index https://test.pypi.org/simple/ --index-strategy unsafe-best-match --with sunnyday-tegoni -- python -c "import sunnyday"
```

**6. PyPI.** Stesso comando con un token creato su pypi.org, senza `--index`:

```powershell
$env:UV_PUBLISH_TOKEN = "pypi-..."
uv publish
```

**7. Verifica.** Da un altro progetto: `uv add sunnyday-tegoni` oppure
`pip install sunnyday-tegoni`.

---

## §9. Il metodo del corso e quello di oggi

| Nel corso                                    | Oggi                                                     |
| -------------------------------------------- | -------------------------------------------------------- |
| `setup.py`                                   | `pyproject.toml` con `[build-system]`                    |
| `python setup.py sdist`                      | `uv build`                                               |
| `twine upload` con username e password       | `uv publish` con API token, oppure Trusted Publishing    |
| classifier per licenza e versioni di Python  | `license = "MIT"` e `requires-python`                    |
| pacchetto nella radice del progetto          | pacchetto in `src/`                                      |
