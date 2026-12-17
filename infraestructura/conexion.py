"""Conexión a la base de datos SQLite del proyecto."""
import sqlite3
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RUTA_BD = RAIZ / "agencia.db"
RUTA_ESQUEMA = RAIZ / "db" / "01_esquema.sql"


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
