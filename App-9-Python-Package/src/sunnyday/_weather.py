from dataclasses import dataclass
from typing import Any, Final

import requests


@dataclass(frozen=True)
class CityQuery:
    city: str
    country_code: str


@dataclass(frozen=True)
class CoordsQuery:
    lat: float
    lon: float


_PRIVATE_TOKEN = object()


class Weather:
    API_URL: Final = "https://api.openweathermap.org/data/2.5/forecast"
    REQUEST_TIMEOUT_SECONDS: Final = 10

    def __init__(
        self, api_key: str, *, query: CityQuery | CoordsQuery, _token=object | None
    ) -> None:

        if _token is not _PRIVATE_TOKEN:
            raise PermissionError("Instantiate Weather with Weather.get")

        self._api_key = api_key
        self._query = query
        self.data: dict[str, Any] = {}

    @property
    def _req_params(self) -> dict[str, Any]:
        params = {
            "appid": self._api_key,
            "units": "metric",
            "lang": "it",
        }

        match self._query:
            case CityQuery() as q:
                params |= {"q": f"{q.city},{q.country_code}"}

            #  Le variabili lon ed lat vengono create e popolate direttamente dall'istruzione match al momento  dell'esecuzione. Non vengono definite prima.
            # In Python, questo meccanismo si chiama pattern matching (estrazione per corrispondenza). Quando scrivi CoordsQuery(lon=lon, lat=lat), stai dicendo a Python:
            # 1. Controlla se l'oggetto figura è self._query della classe CoordsQuery.
            # 2. Se lo è, prendi il valore del suo attributo lat, lon e assegnalo a una nuove variabili.
            case CoordsQuery(lon=lon, lat=lat):
                params |= {"lat": lat, "lon": lon}

        return params

    @classmethod
    def get(cls, api_key: str, query: CityQuery | CoordsQuery) -> "Weather":
        """Fetch the 5-day forecast (3-hour steps) for a city or a pair of coordinates.

        Raises `requests.HTTPError` when the API rejects the request
        (for example an invalid API key or an unknown city).
        """
        weather = cls(api_key, query=query, _token=_PRIVATE_TOKEN)

        response = requests.get(
            cls.API_URL,
            params=weather._req_params,
            timeout=cls.REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()

        weather.data = response.json()

        return weather

    def next_12h(self) -> list[dict[str, Any]]:
        """Return the raw forecast entries for the next 12 hours (four 3-hour steps)."""
        return self.data["list"][:4]

    def next_12h_simplified(self) -> list[tuple[str, float, str]]:
        """Return the next 12 hours as `(datetime, temperature in °C, description)` tuples."""
        return [
            (
                forecast["dt_txt"],
                forecast["main"]["temp"],
                forecast["weather"][0]["description"],
            )
            for forecast in self.next_12h()
        ]
