"""Guardar y buscar destinos (tabla destino). Todas las consultas usan parámetros (?)."""
import sqlite3

from dominio.destino import Destino
from dominio.validaciones import (
    LARGO_DESCRIPCION, mismo_nombre, validar_entero, validar_texto,
)


def _a_destino(fila):
    return Destino(fila["des_nombre"], fila["des_descripcion"], fila["des_precio"],
                   id=fila["des_id"])


class DestinoRepositorio:
    def __init__(self, conexion):
        self.conexion = conexion

    def revisar_nombre(self, texto, actual=None):
        """Devuelve el nombre limpio, o ValueError si está mal o ya existe otro igual
        ("Chiloé" y "chiloe" cuentan como iguales). actual es el destino que se modifica:
        si no se le cambia el nombre, no se revisa (por si ya había repetidos antes)."""
        nombre = validar_texto(texto, "el nombre")
        if actual is not None and mismo_nombre(nombre, actual.nombre):
            return nombre
        filas = self.conexion.execute("SELECT des_nombre, des_activo FROM destino").fetchall()
        for fila in filas:
            if mismo_nombre(nombre, fila["des_nombre"]):
                if fila["des_activo"]:
                    raise ValueError("Ya existe un destino con ese nombre.")
                raise ValueError("Ya existe un destino eliminado con ese nombre: "
                                 "recupéralo en vez de crearlo de nuevo.")
        return nombre

    def _validar(self, nombre, descripcion, precio, actual=None):
        nombre = self.revisar_nombre(nombre, actual)
        descripcion = validar_texto(descripcion, "la descripción", LARGO_DESCRIPCION)
        validar_entero(precio, "El precio")
        return nombre, descripcion

    def crear(self, usuario_id, nombre, descripcion, precio):
        """usuario_id es el administrador que registra el destino."""
        nombre, descripcion = self._validar(nombre, descripcion, precio)
        try:
            with self.conexion:
                cursor = self.conexion.execute(
                    "INSERT INTO destino (usu_id, des_nombre, des_descripcion, des_precio) "
                    "VALUES (?, ?, ?, ?)",
                    (usuario_id, nombre, descripcion, precio),
                )
        except sqlite3.IntegrityError:
            raise ValueError("El usuario que registra el destino no existe.")
        return Destino(nombre, descripcion, precio, id=cursor.lastrowid)

    def listar(self, activos=True):
        """Con activos=False devuelve los destinos ocultos."""
        filas = self.conexion.execute(
            "SELECT * FROM destino WHERE des_activo = ? ORDER BY des_nombre", (int(activos),)
        ).fetchall()
        return [_a_destino(fila) for fila in filas]

    def buscar_por_id(self, destino_id):
        """Devuelve el Destino, o None si no existe."""
        fila = self.conexion.execute(
            "SELECT * FROM destino WHERE des_id = ?", (destino_id,)
        ).fetchone()
        return _a_destino(fila) if fila else None

    def modificar(self, destino_id, nombre, descripcion, precio):
        actual = self.buscar_por_id(destino_id)
        if actual is None:
            raise ValueError("No existe ese destino.")
        nombre, descripcion = self._validar(nombre, descripcion, precio, actual)
        with self.conexion:
            self.conexion.execute(
                "UPDATE destino SET des_nombre = ?, des_descripcion = ?, des_precio = ? "
                "WHERE des_id = ?",
                (nombre, descripcion, precio, destino_id),
            )

    def ocultar(self, destino_id):
        """Eliminación reversible: el destino sigue en la base, pero no se puede usar."""
        en_uso = self.conexion.execute(
            "SELECT 1 FROM paquete_destino pd "
            "JOIN paquete_viaje p ON p.paq_id = pd.paq_id "
            "WHERE pd.des_id = ? AND p.paq_activo = 1",
            (destino_id,),
        ).fetchone()
        if en_uso:
            raise ValueError("No se puede eliminar: el destino está en un paquete activo.")
        self._cambiar_activo(destino_id, 0)

    def recuperar(self, destino_id):
        self._cambiar_activo(destino_id, 1)

    def _cambiar_activo(self, destino_id, activo):
        with self.conexion:
            cursor = self.conexion.execute(
                "UPDATE destino SET des_activo = ? WHERE des_id = ?", (activo, destino_id)
            )
        if cursor.rowcount == 0:
            raise ValueError("No existe ese destino.")
