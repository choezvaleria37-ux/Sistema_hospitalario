"""
Consultas BÁSICAS sobre la base de datos hospital_db.
Cada función retorna un cursor/lista lista para imprimir o mostrar en Flask.
"""

from db import pacientes_col, medicos_col, citas_col


def buscar_paciente_por_cedula(cedula: str):
    """1. Buscar un paciente por cédula."""
    return pacientes_col.find_one({"cedula": cedula})


def listar_medicos_por_especialidad(especialidad: str):
    """2. Listar todos los médicos de una especialidad determinada."""
    return list(medicos_col.find({"especialidad": especialidad}))


def listar_citas_de_paciente(paciente_id):
    """3. Listar las citas de un paciente específico."""
    return list(citas_col.find({"paciente_id": paciente_id}))


def listar_citas_pendientes_medico_fecha(medico_id, fecha_inicio, fecha_fin):
    """4. Listar las citas pendientes de un médico en una fecha determinada.
    fecha_inicio / fecha_fin delimitan el día (00:00 a 23:59) porque
    fecha_hora se guarda como datetime completo."""
    return list(citas_col.find({
        "medico_id": medico_id,
        "estado": "pendiente",
        "fecha_hora": {"$gte": fecha_inicio, "$lte": fecha_fin},
    }))


def contar_total_pacientes():
    """5. Contar el total de pacientes registrados."""
    return pacientes_col.count_documents({})


if __name__ == "__main__":
    # Prueba rápida por consola
    print("Total de pacientes:", contar_total_pacientes())
    print("Médicos de Cardiología:", listar_medicos_por_especialidad("Cardiología"))
