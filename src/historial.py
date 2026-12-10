"""
Historial de conversaciones de TravelAI en una base SQLite.

La base se guarda en el archivo historial.db (en la raíz del proyecto)
y se crea sola la primera vez que se usa.

Tablas:
- conversaciones: una fila por conversación (id, título, fecha).
- mensajes: cada mensaje de una conversación (rol, texto, fecha) y,
  en las respuestas del asistente, las preferencias y la validación
  en formato JSON para poder mostrar el resumen al recuperarla.
"""

import json
import sqlite3
from datetime import datetime

from .config import PROJECT_PATH


DB_PATH = PROJECT_PATH / "historial.db"


def conectar():

    conexion = sqlite3.connect(DB_PATH)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")

    return conexion


def inicializar_db():

    with conectar() as conexion:

        conexion.execute("""
            CREATE TABLE IF NOT EXISTS conversaciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                creada_en TEXT NOT NULL
            )
        """)

        conexion.execute("""
            CREATE TABLE IF NOT EXISTS mensajes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversacion_id INTEGER NOT NULL
                    REFERENCES conversaciones(id) ON DELETE CASCADE,
                rol TEXT NOT NULL CHECK (rol IN ('user', 'assistant')),
                contenido TEXT NOT NULL,
                datos TEXT,
                creado_en TEXT NOT NULL
            )
        """)


def _ahora():

    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def crear_conversacion(primer_mensaje):
    """
    Crea una conversación nueva. El título son las primeras
    palabras del primer mensaje del usuario.
    """

    titulo = primer_mensaje.strip().replace("\n", " ")

    if len(titulo) > 60:
        titulo = titulo[:60].rsplit(" ", 1)[0] + "..."

    with conectar() as conexion:

        cursor = conexion.execute(
            "INSERT INTO conversaciones (titulo, creada_en) VALUES (?, ?)",
            (titulo, _ahora())
        )

        return cursor.lastrowid


def guardar_mensaje(conversacion_id, rol, contenido, datos=None):

    datos_json = json.dumps(datos, ensure_ascii=False) if datos else None

    with conectar() as conexion:

        conexion.execute(
            """
            INSERT INTO mensajes (conversacion_id, rol, contenido, datos, creado_en)
            VALUES (?, ?, ?, ?, ?)
            """,
            (conversacion_id, rol, contenido, datos_json, _ahora())
        )


def listar_conversaciones():
    """
    Devuelve las conversaciones guardadas, de la más nueva
    a la más vieja.
    """

    with conectar() as conexion:

        filas = conexion.execute(
            "SELECT id, titulo, creada_en FROM conversaciones ORDER BY id DESC"
        ).fetchall()

    return [dict(fila) for fila in filas]


def obtener_mensajes(conversacion_id):

    with conectar() as conexion:

        filas = conexion.execute(
            """
            SELECT rol, contenido, datos FROM mensajes
            WHERE conversacion_id = ?
            ORDER BY id
            """,
            (conversacion_id,)
        ).fetchall()

    mensajes = []

    for fila in filas:

        mensajes.append({
            "rol": fila["rol"],
            "contenido": fila["contenido"],
            "datos": json.loads(fila["datos"]) if fila["datos"] else None
        })

    return mensajes


def actualizar_titulo(conversacion_id):
    """
    Pone como título de la conversación los destinos consultados
    en ella, por ejemplo: "Buenos Aires (3 días), Córdoba (2 días)".
    Cada destino aparece una sola vez, con la cantidad de días más
    reciente. Si no se detectó ningún destino, se deja el título original.
    """

    dias_por_destino = {}

    for mensaje in obtener_mensajes(conversacion_id):

        if not mensaje["datos"]:
            continue

        preferencias = mensaje["datos"]["preferencias"]
        destino = preferencias.get("destino")

        if destino:
            dias_por_destino[destino] = preferencias.get("dias")

    if not dias_por_destino:
        return

    partes = []

    for destino, dias in dias_por_destino.items():

        if dias:
            partes.append(f"{destino} ({dias} {'día' if dias == 1 else 'días'})")
        else:
            partes.append(destino)

    with conectar() as conexion:

        conexion.execute(
            "UPDATE conversaciones SET titulo = ? WHERE id = ?",
            (", ".join(partes), conversacion_id)
        )


def eliminar_conversacion(conversacion_id):

    with conectar() as conexion:

        conexion.execute(
            "DELETE FROM conversaciones WHERE id = ?",
            (conversacion_id,)
        )


inicializar_db()