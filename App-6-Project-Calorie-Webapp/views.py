from typing import cast

from flask import request
from flask.templating import render_template
from flask.views import MethodView

from calorie import Calorie
from forms import CalorieForm
from temperature import Temperature, TemperatureUnavailableError


class HomePage(MethodView):
    def get(self):
        return render_template("index.html")


class CalculateCaloriesPage(MethodView):
    def get(self):
        return render_template(
            "calculate_calories_page.html",
            caloriesform=CalorieForm(),
        )

    def post(self):
        calories_form = CalorieForm(request.form)

        if not calories_form.validate():
            return render_template(
                "calculate_calories_page.html",
                caloriesform=calories_form,
            )

        # validate() con InputRequired garantisce i campi valorizzati, Pylance non può dedurlo
        try:
            temperature = Temperature(
                country_code=cast(str, calories_form.country_code.data),
                city=cast(str, calories_form.city.data),
            ).fetch()
        except TemperatureUnavailableError:
            return render_template(
                "calculate_calories_page.html",
                caloriesform=calories_form,
                error=(
                    "Temperatura non disponibile: controlla città e codice paese, "
                    "oppure riprova più tardi."
                ),
            )

        calorie = Calorie(
            weight=cast(float, calories_form.weight.data),
            height=cast(float, calories_form.height.data),
            age=cast(int, calories_form.age.data),
            temperature=temperature,
        )

        return render_template(
            "calculate_calories_page.html",
            caloriesform=calories_form,
            calories=calorie.calculate(),
        )
