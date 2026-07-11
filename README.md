# Sistema de Gestión Hospitalaria / Citas Médicas

Proyecto Final — Base de Datos Avanzadas (MongoDB Atlas + Flask + PyMongo)

> **TODO:** agrega aquí tu nombre, el de tu(s) compañero(s) de grupo, materia, docente y fecha de entrega.

## 1. Requisitos

- Python 3.10+
- Una cuenta gratuita en [MongoDB Atlas](https://www.mongodb.com/cloud/atlas/register)

## 2. Instalación

```bash
cd hospital_mongo_flask
python -m venv venv
source venv/bin/activate        # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 3. Configurar la conexión a Atlas

1. En Atlas, crea un cluster gratuito (M0) y una base llamada `hospital_db`.
2. En "Database Access" crea un usuario y contraseña.
3. En "Network Access" agrega tu IP (o `0.0.0.0/0` para pruebas).
4. Copia tu cadena de conexión ("Connect" → "Drivers").
5. Copia `.env.example` como `.env` y pega ahí tu cadena real:

```bash
cp .env.example .env
```

```
MONGO_URI=mongodb+srv://usuario:password@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
DB_NAME=hospital_db
FLASK_SECRET_KEY=una-clave-cualquiera
```

**El archivo `.env` nunca se sube a GitHub** (ya está en `.gitignore`); así se cumple el requisito de no exponer la cadena de conexión en el código.

## 4. Poblar datos de ejemplo (opcional pero recomendado)

```bash
python seed_data.py
```

Esto crea 4 médicos, 5 pacientes y 10 citas de ejemplo (incluye 2 citas iguales
a propósito, para poder demostrar la consulta de "conflicto de horario"), y
crea los índices del proyecto.

## 5. Ejecutar el sistema

```bash
python app.py
```

Abre `http://127.0.0.1:5000` en el navegador.

## 6. Estructura del proyecto

```
hospital_mongo_flask/
├── app.py                     # Rutas Flask (mini sistema web)
├── db.py                      # Conexión a Atlas + creación de índices
├── seed_data.py                # Carga de datos de ejemplo
├── consultas/
│   ├── basicas.py              # 5 consultas básicas
│   ├── avanzadas.py            # 5 consultas avanzadas
│   └── agregaciones.py         # 3 pipelines de agregación (2 obligatorios + 1 extra)
├── templates/                  # Vistas HTML (Jinja2 + Bootstrap)
├── static/style.css
├── .env.example                 # Plantilla de variables de entorno
└── requirements.txt
```

## 7. Dónde está cada requisito del entregable

| Requisito | Dónde está |
|---|---|
| Modelo de datos y justificación | `modelo_datos.docx` (documento aparte) |
| 5 consultas básicas | `consultas/basicas.py` |
| 5 consultas avanzadas | `consultas/avanzadas.py` |
| 2+ pipelines de agregación | `consultas/agregaciones.py` |
| Formulario registrar paciente + síntomas | ruta `/pacientes/registrar` |
| Formulario reservar cita (filtrable por especialidad) | ruta `/citas/reservar` |
| Listado de citas + actualizar estado | ruta `/citas` |
| Vista de una agregación (reporte) | ruta `/reportes/ocupacion` |
| Apartado con todas las consultas del sistema | ruta `/consultas` |
| Conexión a Atlas sin exponer cadena | `db.py` + `.env` |

## 8. Para las capturas que pide el entregable

- **NoSQLBooster**: conéctate con la misma cadena de tu `.env`, corre las
  consultas de `consultas/basicas.py` y `consultas/avanzadas.py` traducidas a
  `db.pacientes.find(...)` / `db.citas.aggregate([...])`, y exporta los
  resultados.
- **Atlas**: entra al cluster → Collections → capturas de `pacientes`,
  `medicos`, `citas` con documentos de ejemplo, y de la pestaña "Indexes"
  para mostrar los índices creados por `crear_indices()`.

## 9. Notas de diseño rápidas

- `sintomas` va **embebido** dentro de `pacientes` (es información que
  siempre se consulta junto al paciente y no crece de forma descontrolada).
- `citas` **referencia** a `pacientes` y `medicos` mediante `paciente_id` y
  `medico_id` (relación muchos-a-muchos que crece de forma independiente).
- El detalle completo de esta justificación está en `modelo_datos.docx`.
