"""
Script de carga de datos de ejemplo.
Ejecutar UNA sola vez: python seed_data.py
Borra las colecciones si ya existen datos, para evitar duplicados al probar.
"""

from datetime import datetime, timedelta
from db import pacientes_col, medicos_col, citas_col, crear_indices

# ---------------------------------------------------------------------------
# Limpieza previa (útil mientras se está probando el proyecto)
# ---------------------------------------------------------------------------
pacientes_col.delete_many({})
medicos_col.delete_many({})
citas_col.delete_many({})

# ---------------------------------------------------------------------------
# Médicos
# ---------------------------------------------------------------------------
medicos = [
    {
        "nombre": "Dr. Carlos Mendoza",
        "especialidad": "Cardiología",
        "cedula_profesional": "MED-001",
        "horario_atencion": {"dias": ["Lunes", "Miércoles", "Viernes"], "hora_inicio": "08:00", "hora_fin": "13:00"},
        "telefono": "0991234567",
        "costo_consulta": 45.0,
    },
    {
        "nombre": "Dra. Andrea Salazar",
        "especialidad": "Pediatría",
        "cedula_profesional": "MED-002",
        "horario_atencion": {"dias": ["Martes", "Jueves"], "hora_inicio": "09:00", "hora_fin": "15:00"},
        "telefono": "0987654321",
        "costo_consulta": 35.0,
    },
    {
        "nombre": "Dr. Luis Paredes",
        "especialidad": "Medicina General",
        "cedula_profesional": "MED-003",
        "horario_atencion": {"dias": ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"], "hora_inicio": "07:00", "hora_fin": "12:00"},
        "telefono": "0998765432",
        "costo_consulta": 25.0,
    },
    {
        "nombre": "Dra. Mónica Vera",
        "especialidad": "Dermatología",
        "cedula_profesional": "MED-004",
        "horario_atencion": {"dias": ["Miércoles", "Viernes"], "hora_inicio": "10:00", "hora_fin": "16:00"},
        "telefono": "0976543210",
        "costo_consulta": 40.0,
    },
]
medicos_ids = medicos_col.insert_many(medicos).inserted_ids

# ---------------------------------------------------------------------------
# Pacientes
# ---------------------------------------------------------------------------
pacientes = [
    {
        "cedula": "0912345678",
        "nombre": "Juan Pérez",
        "fecha_nacimiento": datetime(1990, 5, 12),
        "genero": "M",
        "telefono": "0991112222",
        "email": "juan.perez@example.com",
        "sintomas": [
            {"sintoma": "dolor de cabeza", "fecha": datetime(2026, 6, 20)},
            {"sintoma": "fiebre", "fecha": datetime(2026, 6, 21)},
        ],
    },
    {
        "cedula": "0923456789",
        "nombre": "María Torres",
        "fecha_nacimiento": datetime(1985, 8, 3),
        "genero": "F",
        "telefono": "0992223333",
        "email": "maria.torres@example.com",
        "sintomas": [
            {"sintoma": "tos", "fecha": datetime(2026, 6, 18)},
            {"sintoma": "dolor de cabeza", "fecha": datetime(2026, 6, 19)},
        ],
    },
    {
        "cedula": "0934567890",
        "nombre": "Pedro Ramírez",
        "fecha_nacimiento": datetime(2015, 2, 25),
        "genero": "M",
        "telefono": "0993334444",
        "email": "pedro.ramirez@example.com",
        "sintomas": [
            {"sintoma": "erupción cutánea", "fecha": datetime(2026, 6, 15)},
        ],
    },
    {
        "cedula": "0945678901",
        "nombre": "Lucía Herrera",
        "fecha_nacimiento": datetime(1998, 11, 30),
        "genero": "F",
        "telefono": "0994445555",
        "email": "lucia.herrera@example.com",
        "sintomas": [
            {"sintoma": "fiebre", "fecha": datetime(2026, 6, 22)},
            {"sintoma": "dolor abdominal", "fecha": datetime(2026, 6, 23)},
        ],
    },
    {
        "cedula": "0956789012",
        "nombre": "Roberto Cedeño",
        "fecha_nacimiento": datetime(1975, 4, 9),
        "genero": "M",
        "telefono": "0995556666",
        "email": "roberto.cedeno@example.com",
        "sintomas": [
            {"sintoma": "dolor de pecho", "fecha": datetime(2026, 6, 17)},
        ],
    },
]
pacientes_ids = pacientes_col.insert_many(pacientes).inserted_ids

# ---------------------------------------------------------------------------
# Citas (algunas completadas con costo, algunas pendientes, algunas canceladas,
# y dos que se traslapan a propósito para poder demostrar la detección de
# conflictos de horario)
# ---------------------------------------------------------------------------
base = datetime(2026, 6, 15, 9, 0)
citas = [
    {"paciente_id": pacientes_ids[0], "medico_id": medicos_ids[0], "fecha_hora": base, "estado": "completada", "motivo": "Chequeo cardíaco", "costo": 45.0},
    {"paciente_id": pacientes_ids[1], "medico_id": medicos_ids[2], "fecha_hora": base + timedelta(days=1), "estado": "completada", "motivo": "Tos persistente", "costo": 25.0},
    {"paciente_id": pacientes_ids[2], "medico_id": medicos_ids[1], "fecha_hora": base + timedelta(days=2), "estado": "pendiente", "motivo": "Control pediátrico", "costo": 35.0},
    {"paciente_id": pacientes_ids[3], "medico_id": medicos_ids[2], "fecha_hora": base + timedelta(days=3), "estado": "cancelada", "motivo": "Dolor abdominal", "costo": 25.0},
    {"paciente_id": pacientes_ids[4], "medico_id": medicos_ids[0], "fecha_hora": base + timedelta(days=4), "estado": "completada", "motivo": "Dolor de pecho", "costo": 45.0},
    {"paciente_id": pacientes_ids[0], "medico_id": medicos_ids[0], "fecha_hora": base + timedelta(days=4), "estado": "pendiente", "motivo": "Seguimiento", "costo": 45.0},  # <- mismo médico y misma fecha_hora que la anterior -> conflicto de horario a propósito
    {"paciente_id": pacientes_ids[1], "medico_id": medicos_ids[3], "fecha_hora": base + timedelta(days=5), "estado": "completada", "motivo": "Erupción en la piel", "costo": 40.0},
    {"paciente_id": pacientes_ids[3], "medico_id": medicos_ids[2], "fecha_hora": base + timedelta(days=6), "estado": "completada", "motivo": "Control general", "costo": 25.0},
    {"paciente_id": pacientes_ids[4], "medico_id": medicos_ids[0], "fecha_hora": base + timedelta(days=7), "estado": "completada", "motivo": "Control cardíaco", "costo": 45.0},
    {"paciente_id": pacientes_ids[2], "medico_id": medicos_ids[1], "fecha_hora": base + timedelta(days=8), "estado": "cancelada", "motivo": "Vacuna", "costo": 35.0},
]
citas_col.insert_many(citas)

crear_indices()

print(f"Listo: {len(medicos_ids)} médicos, {len(pacientes_ids)} pacientes, {len(citas)} citas insertadas.")
