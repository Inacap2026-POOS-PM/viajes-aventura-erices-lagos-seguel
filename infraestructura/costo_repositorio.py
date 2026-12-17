"""Costos asociados de cada paquete (tabla costo_asociado).
Todas las consultas usan parámetros (?)."""
import sqlite3

from dominio.costo import CostoAsociado
from dominio.validaciones import validar_entero, validar_texto


def _a_costo(fila):
    return CostoAsociado(fila["paq_id"], fila["cos_nombre"], fila["cos_monto"],
                         activo=bool(fila["cos_activo"]), id=fila["cos_id"])


def _validar(nombre, monto):
    validar_entero(monto, "El monto")
    return validar_texto(nombre, "el nombre del costo")


class CostoRepositorio:
    def __init__(self, conexion):
        self.conexion = conexion

    def crear(self, paquete_id, nombre, monto):
        nombre = _validar(nombre, monto)
        try:
            with self.conexion:
                cursor = self.conexion.execute(
                    "INSERT INTO costo_asociado (paq_id, cos_nombre, cos_monto) "
                    "VALUES (?, ?, ?)",
                    (paquete_id, nombre, monto),
                )
        except sqlite3.IntegrityError:
            raise ValueError("Ese paquete no existe.")
        return CostoAsociado(paquete_id, nombre, monto, id=cursor.lastrowid)

    def listar(self, paquete_id, activos=True):
        """Costos de un paquete. Con activos=False devuelve los que están ocultos."""
        filas = self.conexion.execute(
            "SELECT * FROM costo_asociado WHERE paq_id = ? AND cos_activo = ? "
            "ORDER BY cos_nombre",
            (paquete_id, int(activos)),
        ).fetchall()
        return [_a_costo(fila) for fila in filas]

    def modificar(self, costo_id, nombre, monto):
        nombre = _validar(nombre, monto)
        with self.conexion:
            cursor = self.conexion.execute(
                "UPDATE costo_asociado SET cos_nombre = ?, cos_monto = ? WHERE cos_id = ?",
                (nombre, monto, costo_id),
            )
        if cursor.rowcount == 0:
            raise ValueError("No existe ese costo.")

    def ocultar(self, costo_id):
        self._cambiar_activo(costo_id, 0)

    def recuperar(self, costo_id):
        self._cambiar_activo(costo_id, 1)

    def _cambiar_activo(self, costo_id, activo):
        with self.conexion:
            cursor = self.conexion.execute(
                "UPDATE costo_asociado SET cos_activo = ? WHERE cos_id = ?", (activo, costo_id)
            )
        if cursor.rowcount == 0:
            raise ValueError("No existe ese costo.")
