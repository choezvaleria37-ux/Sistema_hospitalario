"""
Conexión a MongoDB Atlas.

IMPORTANTE: la cadena de conexión NUNCA se escribe aquí directamente.
Se carga desde el archivo .env (variable MONGO_URI), que no se sube a GitHub.
"""

import os
from dotenv import load_dotenv
from pymongo import MongoClient, ASCENDING

load_dotenv()

MONGO_URI = os.environ.get("MONGO_URI")
DB_NAME = os.environ.get("DB_NAME", "hospital_db")

if not MONGO_URI:
    raise RuntimeError(
        "No se encontró MONGO_URI. Copia .env.example como .env y coloca tu "
        "cadena de conexión de MongoDB Atlas."
    )

client = MongoClient(MONGO_URI)
db = client[DB_NAME]

pacientes_col = db["pacientes"]
medicos_col = db["medicos"]
citas_col = db["citas"]


def crear_indices():
    """
    Crea los índices que sustentan el proyecto (para la captura de 'índices
    creados' que pide el entregable). Se puede ejecutar varias veces sin
    problema, MongoDB ignora los índices que ya existen.
    """
    pacientes_col.create_index([("cedula", ASCENDING)], unique=True)
    medicos_col.create_index([("cedula_profesional", ASCENDING)], unique=True)
    medicos_col.create_index([("especialidad", ASCENDING)])
    citas_col.create_index([("paciente_id", ASCENDING)])
    citas_col.create_index([("medico_id", ASCENDING), ("fecha_hora", ASCENDING)])
    citas_col.create_index([("estado", ASCENDING)])
    print("Índices creados/verificados correctamente.")


if __name__ == "__main__":
    crear_indices()
