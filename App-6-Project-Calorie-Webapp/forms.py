from wtforms import FloatField, Form, IntegerField, StringField, SubmitField
from wtforms.validators import InputRequired


class CalorieForm(Form):
    # Usa le traduzioni italiane incluse in WTForms per i messaggi di errore
    class Meta:
        locales = ("it_IT", "it")

    weight = FloatField("Inserisci il tuo peso", validators=[InputRequired()])
    height = FloatField("Inserisci la tua altezza", validators=[InputRequired()])
    age = IntegerField("Inserisci la tua eta", validators=[InputRequired()])
    country_code = StringField(
        "Inserisci il codice del tuo paese",
        validators=[InputRequired()],
    )
    city = StringField(
        "Inserisci la tua citta",
        validators=[InputRequired()],
    )
    button = SubmitField("Calcola calorie")
