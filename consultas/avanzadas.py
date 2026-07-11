"""
Consultas AVANZADAS sobre la base de datos hospital_db.
"""

from db import pacientes_col, medicos_col, citas_col


def pacientes_por_sintoma(sintoma: str):
    """1. Pacientes que reportan un síntoma específico
    (búsqueda dentro del arreglo 'sintomas' con $elemMatch)."""
    return list(pacientes_col.find({
        "sintomas": {"$elemMatch": {"sintoma": sintoma}}
    }))


def citas_canceladas_en_rango(fecha_inicio, fecha_fin):
    """2. Citas canceladas dentro de un rango de fechas."""
    return list(citas_col.find({
        "estado": "cancelada",
        "fecha_hora": {"$gte": fecha_inicio, "$lte": fecha_fin},
    }))


def pacientes_con_mas_de_n_citas_completadas(n: int):
    """3. Pacientes con más de N citas completadas.
    Se agrupa por paciente_id y se filtra con $match sobre el conteo."""
    pipeline = [
        {"$match": {"estado": "completada"}},
        {"$group": {"_id": "$paciente_id", "total_completadas": {"$sum": 1}}},
        {"$match": {"total_completadas": {"$gt": n}}},
        {"$lookup": {
            "from": "pacientes",
            "localField": "_id",
            "foreignField": "_id",
            "as": "paciente",
        }},
        {"$unwind": "$paciente"},
        {"$project": {
            "_id": 0,
            "paciente_id": "$_id",
            "nombre": "$paciente.nombre",
            "total_completadas": 1,
        }},
    ]
    return list(citas_col.aggregate(pipeline))


def medicos_sin_citas_en_semana(fecha_inicio_semana, fecha_fin_semana):
    """4. Médicos sin citas asignadas en una semana determinada.
    Se obtienen los medico_id que SÍ tienen cita en esa semana y se
    excluyen con $nin sobre la colección de médicos."""
    medicos_con_cita = citas_col.distinct("medico_id", {
        "fecha_hora": {"$gte": fecha_inicio_semana, "$lte": fecha_fin_semana}
    })
    return list(medicos_col.find({"_id": {"$nin": medicos_con_cita}}))


def conflictos_de_horario():
    """5. Detección de conflictos de horario: citas que coinciden en
    fecha/hora para un mismo médico (mismo medico_id + misma fecha_hora,
    2 o más citas)."""
    pipeline = [
        {"$group": {
            "_id": {"medico_id": "$medico_id", "fecha_hora": "$fecha_hora"},
            "total": {"$sum": 1},
            "citas": {"$push": "$_id"},
        }},
        {"$match": {"total": {"$gt": 1}}},
        {"$lookup": {
            "from": "medicos",
            "localField": "_id.medico_id",
            "foreignField": "_id",
            "as": "medico",
        }},
        {"$unwind": "$medico"},
        {"$project": {
            "_id": 0,
            "medico": "$medico.nombre",
            "fecha_hora": "$_id.fecha_hora",
            "total_citas_en_conflicto": "$total",
            "citas_ids": "$citas",
        }},
    ]
    return list(citas_col.aggregate(pipeline))


if __name__ == "__main__":
    print("Pacientes con fiebre:", pacientes_por_sintoma("fiebre"))
    print("Conflictos de horario:", conflictos_de_horario())
