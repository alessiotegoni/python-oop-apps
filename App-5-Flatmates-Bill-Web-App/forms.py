from datetime import datetime

from wtforms import (
    DateField,
    FieldList,
    FloatField,
    Form,
    FormField,
    IntegerField,
    StringField,
    SubmitField,
)
from wtforms.validators import InputRequired


class FlatmateForm(Form):
    name = StringField("Name: ", validators=[InputRequired()])
    days_in_house = IntegerField("Days in the house: ", validators=[InputRequired()])


class BillForm(Form):
    amount = FloatField("Bill Amount: ", validators=[InputRequired()], default=100)
    period = DateField(
        "Bill Period: ",
        validators=[InputRequired()],
        default=datetime.now().astimezone(),
    )
    flatmates = FieldList(FormField(FlatmateForm), min_entries=2)

    button = SubmitField("Calculate")
