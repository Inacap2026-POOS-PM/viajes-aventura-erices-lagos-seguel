"""Conexión a la base de datos SQLite del proyecto."""
import sqlite3
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RUTA_BD = RAIZ / "agencia.db"
RUTA_ESQUEMA = RAIZ / "db" / "01_esquema.sql"

# Columnas que se agregaron después de crear las primeras bases (tabla, columna).
COLUMNAS_NUEVAS = (("destino", "des_activo"), ("paquete_viaje", "paq_activo"))


def conectar(ruta=RUTA_BD):
    conexion = sqlite3.connect(ruta)
    conexion.row_factory = sqlite3.Row
    # SQLite trae las llaves foráneas apagadas; sin esto se podría
    # guardar una reserva de un paquete que no existe.
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def crear_tablas(conexion):
    esquema = RUTA_ESQUEMA.read_text(encoding="utf-8")
    conexion.executescript(esquema)
    # CREATE TABLE IF NOT EXISTS no cambia una tabla que ya existe. Si la base es
    # antigua, se agregan las columnas que faltan sin borrar ningún dato.
    for tabla, columna in COLUMNAS_NUEVAS:
        existentes = [fila["name"] for fila in conexion.execute(f"PRAGMA table_info({tabla})")]
        if columna not in existentes:
            conexion.execute(
                f"ALTER TABLE {tabla} ADD COLUMN {columna} INTEGER NOT NULL DEFAULT 1"
            )
    conexion.commit()
