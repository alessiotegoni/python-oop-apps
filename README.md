# Python OOP Apps

Nove app scritte in Python per esercitarsi con la programmazione a oggetti, seguendo un corso Udemy sull'OOP avanzata. Ogni cartella è un progetto indipendente con le sue dipendenze.

| App | Cosa fa | Strumenti |
| --- | --- | --- |
| [1. Geometry Game](App-1-Geometry-Game) | Gioco sui punti e i rettangoli, disegnato a schermo | turtle |
| [2. Flatmates Bill](App-2-Flatmates-Bill) | Divide una bolletta tra coinquilini in base ai giorni di presenza e genera un PDF | fpdf2 |
| [3. Math Painting](App-3-Project-Math-Painting) | Disegna quadrati e rettangoli su un'immagine | NumPy, Pillow |
| [4. Webcam Photo Sharer](App-4-Webcam-Photo-Sharer) | Scatta una foto dalla webcam, la carica online e crea un link | Kivy, Filestack |
| [5. Flatmates Bill Web App](App-5-Flatmates-Bill-Web-App) | Versione web della App 2 | Flask, WTForms |
| [6. Calorie Web App](App-6-Project-Calorie-Webapp) | Calcola il fabbisogno calorico anche in base alla temperatura della città | Flask, OpenWeather |
| [7. Automated Emails](App-7-Automated-Emails) | Invia ogni mattina le notizie sull'argomento scelto da ogni destinatario | asyncio, HTTPX, pandas |
| [8. Cinema Ticket Booking](App-8-Cinema-Ticket-Booking) | Prenota un posto, addebita la carta e genera il biglietto in PDF | SQLite, fpdf2 |
| [9. Python Package](App-9-Python-Package) | Libreria per le previsioni meteo, pronta per PyPI | OpenWeatherMap |

## Avvio

Serve [uv](https://docs.astral.sh/uv/). Le app 1-8 si avviano dalla loro cartella, per esempio:

```bash
cd App-8-Cinema-Ticket-Booking
uv run main.py
```

Alcune app leggono le credenziali da un file `.env` nella propria cartella:

| App | Variabili |
| --- | --- |
| 4 | `FILESTACK_API_KEY` |
| 6 | `OPENWEATHER_API_KEY` |
| 7 | `NEWS_API_KEY`, `YAGMAIL_SENDER_USER`, `MY_GMAIL_PASSWORD` |

La App 7 legge i destinatari da `people.xlsx`, che non è versionato: va creato con le colonne `name`, `surname`, `email` e `interest`.
