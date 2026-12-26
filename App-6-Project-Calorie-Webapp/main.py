from typing import Final

from dotenv import load_dotenv
from flask import Flask

from views import CalculateCaloriesPage, HomePage

load_dotenv()

PAGES: Final = [
    {"rule": "/", "view_func": HomePage.as_view("home_page")},
    {
        "rule": "/calculate-calories",
        "view_func": CalculateCaloriesPage.as_view("calculate_calories_page"),
    },
]

app = Flask(__name__)

for page in PAGES:
    app.add_url_rule(**page)

if __name__ == "__main__":
    app.run(debug=True)
