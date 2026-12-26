from typing import Final

from flask import Flask

from views import BillFormPage, HomePage, ResultsPage

PAGES: Final = [
    {"rule": "/", "view_func": HomePage.as_view("home_page")},
    {"rule": "/bill", "view_func": BillFormPage.as_view("bill_form_page")},
    {"rule": "/bill-results", "view_func": ResultsPage.as_view("bill_results_page")},
]

app = Flask(__name__)

for page in PAGES:
    app.add_url_rule(**page)

app.run(debug=True)
