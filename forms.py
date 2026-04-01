from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, RadioField, SelectMultipleField,SelectField
from wtforms import validators
from wtforms import HiddenField
from wtforms.widgets import ListWidget, CheckboxInput
from wtforms.validators import ValidationError

class reportesForm(FlaskForm):

    mes = SelectField(
        'Mes',
        choices=[
            ('1', 'Enero'),
            ('2', 'Febrero'),
            ('3', 'Marzo'),
            ('4', 'Abril'),
            ('5', 'Mayo'),
            ('6', 'Junio'),
            ('7', 'Julio'),
            ('8', 'Agosto'),
            ('9', 'Septiembre'),
            ('10', 'Octubre'),
            ('11', 'Noviembre'),
            ('12', 'Diciembre')
        ],
        validators=[validators.InputRequired()]
    )

    dia = SelectField(
        'Día',
        choices=[('', 'Todos')] + [(str(i), str(i)) for i in range(1, 32)],
        validators=[validators.Optional()]
    )

class pedidosForm(FlaskForm):
    id = HiddenField()

    nombre = StringField('Nombre', [
        validators.DataRequired(),
        validators.Length(min=4, max=50)
    ])

    direccion = StringField('Dirección', [
        validators.DataRequired(),
        validators.Length(min=2, max=100)
    ])

    telefono = StringField('Teléfono', [
        validators.DataRequired(),
        validators.Length(min=10, max=15)
    ])

    cantidadPizzas = IntegerField('Cantidad',[
                        validators.InputRequired(message="El campo es requerido"),
                        validators.NumberRange(min=1,max=1000, message="Ingresa un valor valido")])

    tamanio = RadioField('Tamaño', choices=[
        ('chica', 'Chica ($40)'),
        ('mediana', 'Mediana ($80)'),
        ('grande', 'Grande ($120)')
    ], default='mediana')

    ingredientes = SelectMultipleField('Ingredientes',
        choices=[
            ('pepperoni', 'Pepperoni (+$10)'),
            ('jamon', 'Jamón (+$10)'),
            ('champinones', 'Champiñones (+$10)'),
            ('piña', 'Piña (+$10)')
        ],
        option_widget=CheckboxInput(),
        widget=ListWidget(prefix_label=False)
    )

    def validate_ingredientes(form, field):
        if not field.data:
            raise ValidationError("Debes seleccionar al menos un ingrediente")