from flask import Flask, render_template, request, redirect,url_for, session
from flask import flash
from flask_wtf.csrf import CSRFProtect
from config import DevelopmentConfig
from flask import g
from flask_migrate import Migrate
from datetime import datetime,date
from reportes import reportes
from sqlalchemy import func
import forms

from models import db 
from models import Pedidos, Pizzas, Clientes, DetallePedido 

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

db.init_app(app)

migrate = Migrate(app, db)
csrf = CSRFProtect(app)

app.register_blueprint(reportes, url_prefix='/reportes')

@app.route("/index")
@app.route("/", methods=["GET", "POST"])
def ordenar():

    create_form = forms.pedidosForm(meta={'csrf': True})
    hoy = date.today()
    ventas = db.session.query(
			Clientes.nombre,
			func.sum(Pedidos.total)
		).join(Clientes).filter(
			Pedidos.fecha == hoy
		).group_by(
			Clientes.nombre
		).all()
    
    total_dia = sum(v[1] for v in ventas)
    if "carrito" not in session:
        session["carrito"] = []

    if create_form.validate_on_submit():
        nombre = create_form.nombre.data
        direccion = create_form.direccion.data
        telefono = create_form.telefono.data
        tamanio = create_form.tamanio.data
        ingredientes = create_form.ingredientes.data

        cantidad = request.form.get("cantidadPizzas", "1")
        try:
           cantidad = int(cantidad)
        except:
           cantidad = 1

        precios = {
            "chica": 50,
            "mediana": 80,
            "grande": 120
        }

        precio_base = precios.get(tamanio, 0)
        extra = len(ingredientes) * 10

        subtotal = (precio_base + extra) * cantidad

        pizza = {
            "tamanio": tamanio,
            "ingredientes": ingredientes,
            "cantidad": cantidad,
            "subtotal": subtotal
        }
        session["cliente"] = {
			"nombre": nombre,
			"direccion": direccion,
			"telefono": telefono
		}
        
        carrito = session["carrito"]
        carrito.append(pizza)
        session["carrito"] = carrito
        
    return render_template("pedidos/ordenes.html",
                           carrito=session["carrito"],
                           form=create_form,ventas=ventas,total_dia=total_dia)

@app.route("/terminar", methods=["POST"])
def terminar():

    carrito = session.get("carrito", [])
    cliente_data = session.get("cliente")

    if not carrito:
        flash("No hay pizzas en el carrito", "warning")
        return redirect(url_for("ordenar"))

    nombre = cliente_data["nombre"]
    direccion = cliente_data["direccion"]
    telefono = cliente_data["telefono"]

    cliente = Clientes(
        nombre=nombre,
        direccion=direccion,
        telefono=telefono
    )

    db.session.add(cliente)
    db.session.commit()

    total = sum(p["subtotal"] for p in carrito)

    pedido = Pedidos(
        id_cliente=cliente.id_cliente,
        total=total
    )

    db.session.add(pedido)
    db.session.commit()

    for p in carrito:

        pizza = Pizzas(
            tamano=p["tamanio"],
            ingredientes=",".join(p["ingredientes"]),
            precio=p["subtotal"] / p["cantidad"]
        )

        db.session.add(pizza)
        db.session.flush()  #ESTO GENERA EL ID SIN COMMIT

        detalle = DetallePedido(
            id_pedido=pedido.id_pedido,
            id_pizza=pizza.id_pizza,
            cantidad=p["cantidad"],
            subtotal=p["subtotal"]
        )

        db.session.add(detalle)

    db.session.commit()

    session["carrito"] = []

    flash(f"Pedido guardado correctamente. Total: ${total}", "success")
    return redirect(url_for("ordenar"))

@app.route("/quitar/<int:index>")
def quitar(index):

    carrito = session.get("carrito", [])

    if 0 <= index < len(carrito):
        carrito.pop(index)

    session["carrito"] = carrito

    return redirect(url_for("ordenar"))

@app.route("/cancelar", methods=["POST"])
def cancelar():
    session["carrito"] = []
    return redirect(url_for("ordenar"))

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'),404

if __name__ == '__main__':
	#csrf.init_app(app) - Lo comentamos por que ya está inicializado el csrf 
	with app.app_context():
		db.create_all()
	app.run(debug=True)
