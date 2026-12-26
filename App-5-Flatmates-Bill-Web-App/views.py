from datetime import datetime, time

from flask import request
from flask.templating import render_template
from flask.views import MethodView

from flatmates_bill import flat
from forms import BillForm, FlatmateForm


class HomePage(MethodView):
    def get(self):
        return render_template("index.html")


class BillFormPage(MethodView):
    def get(self):
        return render_template(
            "bill_form_page.html",
            bill_form=BillForm(),
            flatmate_template=FlatmateForm(prefix="flatmates-__INDEX__-"),
        )


class ResultsPage(MethodView):
    def post(self):
        bill_form = BillForm(request.form)

        flatmates = [flat.Flatmate(**entry) for entry in bill_form.flatmates.data]

        bill_amount = bill_form.amount.data
        bill_period = bill_form.period.data

        bill = flat.Bill(
            amount=bill_amount if bill_amount else 0,
            period=datetime.combine(bill_period, time.min)
            if bill_period
            else datetime.now().astimezone(),
        )

        return render_template(
            "bill_results_page.html",
            flatmates_pays=[
                (flatmate.name, f"{flatmate.pays(bill, flatmates): .2f}")
                for flatmate in flatmates
            ],
        )
