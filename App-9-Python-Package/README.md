# sunnyday-tegoni

Simple weather forecasts from the [OpenWeatherMap](https://openweathermap.org/) 5-day forecast API.

## Installation

```bash
pip install sunnyday-tegoni
```

The distribution is called `sunnyday-tegoni`, but you import it as `sunnyday`.

## Usage

You need a free API key from [openweathermap.org](https://home.openweathermap.org/api_keys).

```python
from sunnyday import CityQuery, CoordsQuery, Weather

weather = Weather.get("YOUR_API_KEY", CityQuery(city="Madrid", country_code="ES"))
# or by coordinates
weather = Weather.get("YOUR_API_KEY", CoordsQuery(lat=40.4, lon=-3.7))

for when, temperature, description in weather.next_12h_simplified():
    print(when, temperature, description)
```

- `next_12h()` returns the raw API entries for the next 12 hours.
- `next_12h_simplified()` returns `(datetime, temperature in °C, description)` tuples.
- The full API response is available in `weather.data`.

Temperatures are in °C and descriptions are in Italian.

## License

MIT
