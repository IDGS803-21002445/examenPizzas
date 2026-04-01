from flask import Flask, render_template, request, redirect,url_for
from flask import flash
from flask_wtf.csrf import CSRFProtect
from config import DevelopmentConfig
from flask import g
import forms
from flask_migrate import Migrate
from models import db
from . import reportes
from models import Pedidos
from flask import render_template, request, redirect, url_for
import forms
from sqlalchemy import extract
from datetime import date

@reportes.route("/reportes", methods=["GET", "POST"])
def consultas():

    form = forms.reportesForm()

    ventas = []
    total = 0
    hoy = date.today()

    if form.validate_on_submit():

        from sqlalchemy import extract

        mes = form.mes.data
        dia = form.dia.data

        query = Pedidos.query
        query = query.filter(extract('month', Pedidos.fecha) == mes)

        if dia:
            query = query.filter(extract('day', Pedidos.fecha) == dia)

        ventas = query.all()

    else:
        #traer ventas del día actual
        ventas = Pedidos.query.filter(Pedidos.fecha == hoy).all()

    # calcular total
    total = sum(v.total for v in ventas)

    return render_template(
        "reportes/reportes.html",
        form=form,
        ventas=ventas,
        total=total
    )

@reportes.route("/consultar", methods=["GET", "POST"])
def consultar():

    form = forms.reportesForm()
    ventas = []
    total_ventas = 0

    if form.validate_on_submit():

        mes = int(form.mes.data)

        #manejar día (puede venir vacío '')
        dia = form.dia.data
        query = Pedidos.query

        # filtro por mes
        query = query.filter(extract('month', Pedidos.fecha) == mes)

        #SOLO si seleccionó un día válido
        if dia != "":
            dia = int(dia)  # convertir a int
            query = query.filter(extract('day', Pedidos.fecha) == dia)

        ventas = query.all()

        total_ventas = sum(p.total for p in ventas)

    return render_template(
        "reportes/reportes.html",
        form=form,
        ventas=ventas,
        total=total_ventas
    )

@reportes.route("/detalle/<int:id>")
def detalle_pedido(id):

    pedido = Pedidos.query.get_or_404(id)

    return render_template(
        "reportes/detalle.html",
        pedido=pedido
    )