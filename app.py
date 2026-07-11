"""
Sistema de Gestión Hospitalaria / Citas Médicas
Proyecto Final - Base de Datos Avanzadas (MongoDB + Flask)

# TODO: Completa aquí tus datos y los de tu grupo antes de entregar
UNIVERSIDAD    = "Universidad de Guayaquil - Facultad de Ciencias Económicas"
MATERIA        = "Base de Datos Avanzadas"
ESTUDIANTE(S)  = "TU NOMBRE COMPLETO AQUÍ"
DOCENTE        = "NOMBRE DEL DOCENTE AQUÍ"
FECHA          = "TODO"
"""

import os
from datetime import datetime
from bson import ObjectId
from bson.errors import InvalidId
from flask import Flask, render_template, request, redirect, url_for, flash

from db import pacientes_col, medicos_col, citas_col
from consultas import basicas, avanzadas, agregaciones

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "clave-temporal-dev")


# ---------------------------------------------------------------------------
# Utilidad para convertir documentos con ObjectId/datetime a algo que
# Jinja pueda imprimir sin problemas
# ---------------------------------------------------------------------------
def oid(id_str):
    try:
        return ObjectId(id_str)
    except InvalidId:
        return None


# ---------------------------------------------------------------------------
# Página principal
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    total_pacientes = basicas.contar_total_pacientes()
    total_medicos = medicos_col.count_documents({})
    total_citas = citas_col.count_documents({})
    citas_pendientes = citas_col.count_documents({"estado": "pendiente"})
    return render_template(
        "index.html",
        total_pacientes=total_pacientes,
        total_medicos=total_medicos,
        total_citas=total_citas,
        citas_pendientes=citas_pendientes,
    )


# ---------------------------------------------------------------------------
# Registro de pacientes (con síntomas)
# ---------------------------------------------------------------------------
@app.route("/pacientes/registrar", methods=["GET", "POST"])
def registrar_paciente():
    if request.method == "POST":
        sintomas_raw = request.form.get("sintomas", "")
        sintomas = [
            {"sintoma": s.strip(), "fecha": datetime.utcnow()}
            for s in sintomas_raw.split(",") if s.strip()
        ]

        paciente = {
            "cedula": request.form["cedula"].strip(),
            "nombre": request.form["nombre"].strip(),
            "fecha_nacimiento": datetime.strptime(request.form["fecha_nacimiento"], "%Y-%m-%d"),
            "genero": request.form["genero"],
            "telefono": request.form.get("telefono", "").strip(),
            "email": request.form.get("email", "").strip(),
            "sintomas": sintomas,
        }

        if pacientes_col.find_one({"cedula": paciente["cedula"]}):
            flash("Ya existe un paciente registrado con esa cédula.", "danger")
            return redirect(url_for("registrar_paciente"))

        pacientes_col.insert_one(paciente)
        flash(f"Paciente {paciente['nombre']} registrado correctamente.", "success")
        return redirect(url_for("registrar_paciente"))

    return render_template("registrar_paciente.html")


# ---------------------------------------------------------------------------
# Reserva de citas
# ---------------------------------------------------------------------------
@app.route("/citas/reservar", methods=["GET", "POST"])
def reservar_cita():
    pacientes = list(pacientes_col.find({}, {"nombre": 1, "cedula": 1}))
    medicos = list(medicos_col.find({}, {"nombre": 1, "especialidad": 1}))
    especialidades = sorted({m["especialidad"] for m in medicos})

    if request.method == "POST":
        cita = {
            "paciente_id": oid(request.form["paciente_id"]),
            "medico_id": oid(request.form["medico_id"]),
            "fecha_hora": datetime.strptime(request.form["fecha_hora"], "%Y-%m-%dT%H:%M"),
            "estado": "pendiente",
            "motivo": request.form.get("motivo", "").strip(),
        }

        medico = medicos_col.find_one({"_id": cita["medico_id"]})
        if medico:
            cita["costo"] = medico.get("costo_consulta", 0)

        # Aviso de conflicto de horario (no bloquea, solo advierte)
        conflicto = citas_col.find_one({
            "medico_id": cita["medico_id"],
            "fecha_hora": cita["fecha_hora"],
        })
        if conflicto:
            flash("Atención: ya existe otra cita con ese médico en la misma fecha/hora.", "warning")

        citas_col.insert_one(cita)
        flash("Cita reservada correctamente.", "success")
        return redirect(url_for("reservar_cita"))

    return render_template(
        "reservar_cita.html",
        pacientes=pacientes,
        medicos=medicos,
        especialidades=especialidades,
    )


# ---------------------------------------------------------------------------
# Listado de citas + actualización de estado
# ---------------------------------------------------------------------------
@app.route("/citas")
def listar_citas():
    pipeline = [
        {"$lookup": {"from": "pacientes", "localField": "paciente_id", "foreignField": "_id", "as": "paciente"}},
        {"$unwind": "$paciente"},
        {"$lookup": {"from": "medicos", "localField": "medico_id", "foreignField": "_id", "as": "medico"}},
        {"$unwind": "$medico"},
        {"$sort": {"fecha_hora": -1}},
    ]
    citas = list(citas_col.aggregate(pipeline))
    return render_template("listar_citas.html", citas=citas)


@app.route("/citas/<cita_id>/estado", methods=["POST"])
def actualizar_estado_cita(cita_id):
    nuevo_estado = request.form["estado"]
    if nuevo_estado not in ("pendiente", "completada", "cancelada"):
        flash("Estado inválido.", "danger")
        return redirect(url_for("listar_citas"))

    citas_col.update_one({"_id": oid(cita_id)}, {"$set": {"estado": nuevo_estado}})
    flash("Estado de la cita actualizado.", "success")
    return redirect(url_for("listar_citas"))


# ---------------------------------------------------------------------------
# Reporte: ocupación por especialidad (resultado de una agregación)
# ---------------------------------------------------------------------------
@app.route("/reportes/ocupacion")
def reporte_ocupacion():
    resultados = agregaciones.ocupacion_por_especialidad()
    return render_template("reporte_ocupacion.html", resultados=resultados)


# ---------------------------------------------------------------------------
# Apartado que muestra TODAS las consultas del proyecto en una sola vista
# ---------------------------------------------------------------------------
@app.route("/consultas")
def vista_consultas():
    hoy = datetime.utcnow()
    inicio_dia = hoy.replace(hour=0, minute=0, second=0)
    fin_dia = hoy.replace(hour=23, minute=59, second=59)

    contexto = {
        "total_pacientes": basicas.contar_total_pacientes(),
        "pacientes_con_fiebre": avanzadas.pacientes_por_sintoma("fiebre"),
        "citas_canceladas": avanzadas.citas_canceladas_en_rango(
            datetime(2020, 1, 1), datetime(2030, 1, 1)
        ),
        "pacientes_frecuentes": avanzadas.pacientes_con_mas_de_n_citas_completadas(0),
        "conflictos": avanzadas.conflictos_de_horario(),
        "ocupacion": agregaciones.ocupacion_por_especialidad(),
        "distribucion_edad": agregaciones.distribucion_pacientes_por_edad(),
        "especialidad_por_sintoma": agregaciones.especialidad_mas_solicitada_por_sintoma(),
    }
    return render_template("consultas.html", **contexto)


if __name__ == "__main__":
    app.run(debug=True)
