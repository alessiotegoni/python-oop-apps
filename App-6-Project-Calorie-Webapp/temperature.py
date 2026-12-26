from typing import Final

import dotenv
import requests
from requests.exceptions import RequestException

OPENWEATHER_API_KEY: Final = dotenv.get_key(
    dotenv_path=".env", key_to_get="OPENWEATHER_API_KEY"
)
OPENWEATHER_URL: Final = "https://api.openweathermap.org/data/2.5/weather"
REQUEST_TIMEOUT_SECONDS: Final = 10


class TemperatureUnavailableError(Exception):
    """La temperatura della città richiesta non si può ottenere da OpenWeather."""


class Temperature:
    def __init__(self, *, country_code: str, city: str) -> None:
        self.country_code = country_code
        self.city = city

    def fetch(self) -> float:
        """Restituisce la temperatura attuale della città in gradi Celsius.

        Raises:
            TemperatureUnavailableError: la città non esiste, la chiave API non è
                valida oppure OpenWeather non è raggiungibile.
        """
        # params -> requests codifica nell'URL spazi e caratteri speciali della città.
        # Se invece l'URL lo costruisci a mano (per esempio un segmento del path, dove
        # params non arriva) usa quote di urllib.parse:
        #   quote("Reggio Emilia") -> "Reggio%20Emilia"
        #   quote("A/B", safe="") -> "A%2FB" (di default "/" non viene codificato)
        try:
            response = requests.get(
                OPENWEATHER_URL,
                params={
                    "q": f"{self.city},{self.country_code}",
                    "appid": OPENWEATHER_API_KEY,
                    "units": "metric",
                    "lang": "it",
                },
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
        except RequestException as e:
            # str(e) contiene l'URL completo con la chiave API: si registrano solo
            # il tipo di errore e il codice di stato
            status_code = e.response.status_code if e.response is not None else None
            print(
                "[temperature] richiesta a OpenWeather fallita:",
                type(e),
                status_code,
            )
            raise TemperatureUnavailableError(
                f"Temperatura non disponibile per {self.city},{self.country_code}"
            ) from e

        return float(response.json()["main"]["temp"])


# Alternativa in stile "discriminated union": dataclass + match
#
# get() restituisce uno tra due tipi invece di lanciare un'eccezione, e il chiamante
# li distingue con match: in ogni case Pylance restringe il tipo (narrowing).
# In Python questo schema è idiomatico per modellare varianti di dati validi
# (eventi, comandi, nodi di un parser), non per gli errori: per quelli si usano
# le eccezioni, come in Temperature.get.
# Per far segnalare a Pylance un case dimenticato, aggiungi
# reportMatchNotExhaustive = true sotto [tool.pyright] in pyproject.toml.
#
# from dataclasses import dataclass
#
#
# @dataclass(frozen=True)
# class TemperatureFound:
#     value: float
#
#
# @dataclass(frozen=True)
# class TemperatureNotFound:
#     error: str
#
#
# type TemperatureResult = TemperatureFound | TemperatureNotFound
#
#
# def get(self) -> TemperatureResult:
#     try:
#         response = requests.get(...)
#         response.raise_for_status()
#     except RequestException as e:
#         return TemperatureNotFound(error=str(e))
#
#     return TemperatureFound(value=float(response.json()["main"]["temp"]))
#
#
# Uso nella view:
#
# match Temperature(country_code=..., city=...).get():
#     case TemperatureNotFound(error=error):
#         return render_template(..., error=error)
#     case TemperatureFound(value=temperature):  # qui temperature è float
#         calorie = Calorie(..., temperature=temperature)


# Web scraping
# Fa richiesta direttamente alla pagina per ricevere l'html
# prende il testo e tramite l'Xpath (percorso che identifica un elemento html)
# ed un extractor va ad estrarre il valore

# def value(self) -> float:
#     # quote Mette in sicurezza il nome della città gestendo spazi o caratteri speciali
#     response = requests.get(
#         f"https://www.timeanddate.com/weather/{quote(self.country)}/{quote(self.city)}",
#         headers={
#             "pragma": "no-cache",
#             "cache-control": "no-cache",
#             "dnt": "1",
#             "upgrade-insecure-requests": "1",
#             "user-agent": "Mozilla/5.0 (X11; CrOS x86_64 8172.45.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/51.0.2704.64 Safari/537.36",
#             "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9",
#             "accept-language": "en-GB,en-US;q=0.9,en;q=0.8",
#         },
#     )
#     print(response.text)
#     # response.raise_for_status()

#     extractor = selectorlib.Extractor.from_yaml_file("temperature.yaml")
#     raw_result = extractor.extract(response.text)["temp"]
#     return float(raw_result.replace("\xa0°C", ""))
