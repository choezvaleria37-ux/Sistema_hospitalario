"""
Pipelines de AGREGACIÓN sobre hospital_db.
Cada pipeline está comentado etapa por etapa, tal como pide el entregable.
"""

from db import citas_col, pacientes_col


def ocupacion_por_especialidad():
    """
    PIPELINE 1: Ocupación por especialidad.
    Total de citas completadas e ingresos (campo 'costo') agrupados por
    especialidad del médico.

    Etapas:
      1. $match   -> nos quedamos solo con citas 'completada'
      2. $lookup  -> traemos los datos del médico (para obtener especialidad)
      3. $unwind  -> "aplanamos" el arreglo que devuelve $lookup
      4. $group   -> agrupamos por especialidad, sumando citas e ingresos
      5. $sort    -> ordenamos de mayor a menor ingreso
    """
    pipeline = [
        {"$match": {"estado": "completada"}},
        {"$lookup": {
            "from": "medicos",
            "localField": "medico_id",
            "foreignField": "_id",
            "as": "medico",
        }},
        {"$unwind": "$medico"},
        {"$group": {
            "_id": "$medico.especialidad",
            "total_citas_completadas": {"$sum": 1},
            "ingresos_totales": {"$sum": "$costo"},
        }},
        {"$sort": {"ingresos_totales": -1}},
        {"$project": {
            "_id": 0,
            "especialidad": "$_id",
            "total_citas_completadas": 1,
            "ingresos_totales": 1,
        }},
    ]
    return list(citas_col.aggregate(pipeline))


def distribucion_pacientes_por_edad():
    """
    PIPELINE 2: Distribución de pacientes por rango de edad.
    Se calcula la edad a partir de fecha_nacimiento y se clasifica en
    rangos (niño, joven, adulto, adulto mayor) usando $bucket.

    Etapas:
      1. $project -> calculamos la edad en años con $dateDiff
      2. $bucket  -> agrupamos en rangos etarios definidos (boundaries)
      3. $sort    -> ordenamos los rangos de menor a mayor edad
      (el $project inicial y el conteo interno de $bucket cuentan como
      las etapas mínimas requeridas: $project, $group/$bucket y $sort)
    """
    pipeline = [
        {"$project": {
            "nombre": 1,
            "edad": {
                "$dateDiff": {
                    "startDate": "$fecha_nacimiento",
                    "endDate": "$$NOW",
                    "unit": "year",
                }
            },
        }},
        {"$bucket": {
            "groupBy": "$edad",
            "boundaries": [0, 12, 18, 40, 65, 120],
            "default": "sin_edad",
            "output": {
                "total_pacientes": {"$sum": 1},
                "nombres": {"$push": "$nombre"},
            },
        }},
        {"$sort": {"_id": 1}},
    ]
    return list(pacientes_col.aggregate(pipeline))


def especialidad_mas_solicitada_por_sintoma():
    """
    PIPELINE 3 (extra / opcional): combina ambas dimensiones -> para cada
    síntoma reportado, qué especialidad médica atendió más citas
    relacionadas con pacientes que reportaron ese síntoma.

    Etapas:
      1. $unwind -> separamos el arreglo 'sintomas' del paciente
      2. $lookup -> traemos las citas de ese paciente
      3. $unwind -> aplanamos las citas
      4. $lookup -> traemos el médico de cada cita (para la especialidad)
      5. $unwind -> aplanamos el médico
      6. $group  -> agrupamos por (síntoma, especialidad) y contamos
      7. $sort   -> ordenamos por total descendente
    """
    pipeline = [
        {"$unwind": "$sintomas"},
        {"$lookup": {
            "from": "citas",
            "localField": "_id",
            "foreignField": "paciente_id",
            "as": "citas_paciente",
        }},
        {"$unwind": "$citas_paciente"},
        {"$lookup": {
            "from": "medicos",
            "localField": "citas_paciente.medico_id",
            "foreignField": "_id",
            "as": "medico",
        }},
        {"$unwind": "$medico"},
        {"$group": {
            "_id": {"sintoma": "$sintomas.sintoma", "especialidad": "$medico.especialidad"},
            "total": {"$sum": 1},
        }},
        {"$sort": {"total": -1}},
        {"$project": {
            "_id": 0,
            "sintoma": "$_id.sintoma",
            "especialidad": "$_id.especialidad",
            "total": 1,
        }},
    ]
    return list(pacientes_col.aggregate(pipeline))


if __name__ == "__main__":
    print("Ocupación por especialidad:")
    for r in ocupacion_por_especialidad():
        print(" ", r)
    print("\nDistribución por edad:")
    for r in distribucion_pacientes_por_edad():
        print(" ", r)
    print("\nEspecialidad más solicitada por síntoma:")
    for r in especialidad_mas_solicitada_por_sintoma():
        print(" ", r)
