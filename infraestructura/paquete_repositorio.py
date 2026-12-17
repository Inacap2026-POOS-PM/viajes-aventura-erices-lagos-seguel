"""Guardar y buscar paquetes (tablas paquete_viaje y paquete_destino).
Todas las consultas usan parámetros (?)."""
import sqlite3
from datetime import datetime

from dominio.destino import Destino
from dominio.paquete import PaqueteTuristico


def _fecha_valida(texto):
    """Revisa la fecha y la devuelve siempre como AAAA-MM-DD."""
    try:
        return datetime.strptime(texto.strip(), "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        raise ValueError("La fecha debe existir y tener el formato AAAA-MM-DD.")


def _validar(nombre, fecha_inicio, fecha_termino, cupos, precio, destinos_ids):
    if not nombre:
        raise ValueError("El nombre del paquete es obligatorio.")
    if fecha_termino < fecha_inicio:
        raise ValueError("La fecha de término no puede ser anterior a la de inicio.")
    if cupos < 0:
        raise ValueError("Los cupos no pueden ser negativos.")
    if precio < 0:
        raise ValueError("El precio no puede ser negativo.")
    if not destinos_ids:
        raise ValueError("El paquete debe tener al menos un destino.")


class PaqueteRepositorio:
    def __init__(self, conexion):
        self.conexion = conexion

    def crear(self, usuario_id, nombre, fecha_inicio, fecha_termino, cupos, precio,
              destinos_ids):
        """destinos_ids es una lista con los id de destinos que ya existen."""
        nombre = nombre.strip()
        fecha_inicio = _fecha_valida(fecha_inicio)
        fecha_termino = _fecha_valida(fecha_termino)
        _validar(nombre, fecha_inicio, fecha_termino, cupos, precio, destinos_ids)
        try:
            # El paquete y sus destinos van en el mismo "with": si un destino
            # no existe, SQLite deshace todo (rollback).
            with self.conexion:
                cursor = self.conexion.execute(
                    "INSERT INTO paquete_viaje (usu_id, paq_nombre, paq_fecha_inicio, "
                    "paq_fecha_termino, paq_cupos, paq_precio) VALUES (?, ?, ?, ?, ?, ?)",
                    (usuario_id, nombre, fecha_inicio, fecha_termino, cupos, precio),
                )
                paquete_id = cursor.lastrowid
                self._guardar_destinos(paquete_id, destinos_ids)
        except sqlite3.IntegrityError:
            raise ValueError("Alguno de los destinos no existe.")
        return self.buscar_por_id(paquete_id)

    def listar(self):
        filas = self.conexion.execute(
            "SELECT * FROM paquete_viaje ORDER BY paq_nombre"
        ).fetchall()
        return [self._a_paquete(fila) for fila in filas]

    def buscar_por_id(self, paquete_id):
        """Devuelve el PaqueteTuristico, o None si no existe."""
        fila = self.conexion.execute(
            "SELECT * FROM paquete_viaje WHERE paq_id = ?", (paquete_id,)
        ).fetchone()
        return self._a_paquete(fila) if fila else None

    def modificar(self, paquete_id, nombre, fecha_inicio, fecha_termino, cupos, precio,
                  destinos_ids):
        nombre = nombre.strip()
        fecha_inicio = _fecha_valida(fecha_inicio)
        fecha_termino = _fecha_valida(fecha_termino)
        _validar(nombre, fecha_inicio, fecha_termino, cupos, precio, destinos_ids)
        try:
            with self.conexion:
                cursor = self.conexion.execute(
                    "UPDATE paquete_viaje SET paq_nombre = ?, paq_fecha_inicio = ?, "
                    "paq_fecha_termino = ?, paq_cupos = ?, paq_precio = ? WHERE paq_id = ?",
                    (nombre, fecha_inicio, fecha_termino, cupos, precio, paquete_id),
                )
                if cursor.rowcount == 0:
                    raise ValueError("No existe ese paquete.")
                # Se quitan los destinos antiguos y se guardan los nuevos.
                self.conexion.execute(
                    "DELETE FROM paquete_destino WHERE paq_id = ?", (paquete_id,)
                )
                self._guardar_destinos(paquete_id, destinos_ids)
        except sqlite3.IntegrityError:
            raise ValueError("Alguno de los destinos no existe.")

    def eliminar(self, paquete_id):
        try:
            with self.conexion:
                # Primero la tabla intermedia, porque apunta al paquete.
                self.conexion.execute(
                    "DELETE FROM paquete_destino WHERE paq_id = ?", (paquete_id,)
                )
                cursor = self.conexion.execute(
                    "DELETE FROM paquete_viaje WHERE paq_id = ?", (paquete_id,)
                )
        except sqlite3.IntegrityError:
            raise ValueError("No se puede eliminar: el paquete tiene reservas.")
        if cursor.rowcount == 0:
            raise ValueError("No existe ese paquete.")

    def _guardar_destinos(self, paquete_id, destinos_ids):
        # set() quita los repetidos: la tabla no acepta el mismo destino dos veces.
        for destino_id in set(destinos_ids):
            self.conexion.execute(
                "INSERT INTO paquete_destino (des_id, paq_id) VALUES (?, ?)",
                (destino_id, paquete_id),
            )

    def _a_paquete(self, fila):
        destinos = self.conexion.execute(
            "SELECT d.* FROM destino d "
            "JOIN paquete_destino pd ON pd.des_id = d.des_id "
            "WHERE pd.paq_id = ? ORDER BY d.des_nombre",
            (fila["paq_id"],),
        ).fetchall()
        return PaqueteTuristico(
            fila["paq_nombre"], fila["paq_fecha_inicio"], fila["paq_fecha_termino"],
            fila["paq_cupos"], fila["paq_precio"],
            destinos=[
                Destino(d["des_nombre"], d["des_descripcion"], d["des_precio"], id=d["des_id"])
                for d in destinos
            ],
            id=fila["paq_id"],
        )
