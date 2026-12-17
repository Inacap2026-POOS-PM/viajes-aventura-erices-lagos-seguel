"""Guardar y buscar destinos (tabla destino). Todas las consultas usan parámetros (?)."""
import sqlite3

from dominio.destino import Destino


def _a_destino(fila):
    return Destino(fila["des_nombre"], fila["des_descripcion"], fila["des_precio"],
                   id=fila["des_id"])


def _validar(nombre, descripcion, precio):
    if not nombre or not descripcion:
        raise ValueError("El nombre y la descripción son obligatorios.")
    if precio < 0:
        raise ValueError("El precio no puede ser negativo.")


class DestinoRepositorio:
    def __init__(self, conexion):
        self.conexion = conexion

    def crear(self, usuario_id, nombre, descripcion, precio):
        """usuario_id es el administrador que registra el destino."""
        nombre, descripcion = nombre.strip(), descripcion.strip()
        _validar(nombre, descripcion, precio)
        with self.conexion:
            cursor = self.conexion.execute(
                "INSERT INTO destino (usu_id, des_nombre, des_descripcion, des_precio) "
                "VALUES (?, ?, ?, ?)",
                (usuario_id, nombre, descripcion, precio),
            )
        return Destino(nombre, descripcion, precio, id=cursor.lastrowid)

    def listar(self):
        filas = self.conexion.execute(
            "SELECT * FROM destino ORDER BY des_nombre"
        ).fetchall()
        return [_a_destino(fila) for fila in filas]

    def buscar_por_id(self, destino_id):
        """Devuelve el Destino, o None si no existe."""
        fila = self.conexion.execute(
            "SELECT * FROM destino WHERE des_id = ?", (destino_id,)
        ).fetchone()
        return _a_destino(fila) if fila else None

    def modificar(self, destino_id, nombre, descripcion, precio):
        nombre, descripcion = nombre.strip(), descripcion.strip()
        _validar(nombre, descripcion, precio)
        with self.conexion:
            cursor = self.conexion.execute(
                "UPDATE destino SET des_nombre = ?, des_descripcion = ?, des_precio = ? "
                "WHERE des_id = ?",
                (nombre, descripcion, precio, destino_id),
            )
        if cursor.rowcount == 0:
            raise ValueError("No existe ese destino.")

    def eliminar(self, destino_id):
        try:
            with self.conexion:
                cursor = self.conexion.execute(
                    "DELETE FROM destino WHERE des_id = ?", (destino_id,)
                )
        except sqlite3.IntegrityError:
            # La llave foránea impide borrar un destino que está en un paquete.
            raise ValueError("No se puede eliminar: el destino está en un paquete.")
        if cursor.rowcount == 0:
            raise ValueError("No existe ese destino.")
