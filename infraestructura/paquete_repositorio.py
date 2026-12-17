"""Guardar y buscar paquetes (tablas paquete_viaje y paquete_destino).
Todas las consultas usan parámetros (?)."""
import sqlite3
from datetime import date, datetime

from dominio.destino import Destino
from dominio.paquete import PaqueteTuristico
from dominio.validaciones import validar_entero, validar_texto


def _fecha_valida(texto):
    """Revisa la fecha y la devuelve siempre como AAAA-MM-DD."""
    try:
        return datetime.strptime(texto.strip(), "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        raise ValueError("La fecha debe existir y tener el formato AAAA-MM-DD.")


def _validar(nombre, fecha_inicio, fecha_termino, cupos, precio, destinos_ids, inicio_minimo):
    """inicio_minimo: hoy al crear. Al modificar, un paquete que ya empezó puede
    conservar su fecha de inicio (igual que en la consola y en la ventana)."""
    nombre = validar_texto(nombre, "el nombre del paquete")
    if fecha_inicio < inicio_minimo:
        raise ValueError("La fecha de inicio no puede ser anterior a hoy.")
    if fecha_termino < fecha_inicio:
        raise ValueError("La fecha de término no puede ser anterior a la de inicio.")
    validar_entero(cupos, "Los cupos")
    # Un paquete a $0 casi siempre es un error de tipeo, por eso se pide al menos $1.
    validar_entero(precio, "El precio por persona", minimo=1)
    if not destinos_ids:
        raise ValueError("El paquete debe tener al menos un destino.")
    return nombre


class PaqueteRepositorio:
    def __init__(self, conexion):
        self.conexion = conexion

    def crear(self, usuario_id, nombre, fecha_inicio, fecha_termino, cupos, precio,
              destinos_ids):
        """destinos_ids es una lista con los id de destinos que ya existen."""
        fecha_inicio = _fecha_valida(fecha_inicio)
        fecha_termino = _fecha_valida(fecha_termino)
        nombre = _validar(nombre, fecha_inicio, fecha_termino, cupos, precio, destinos_ids,
                          date.today().isoformat())
        self._revisar_destinos(destinos_ids)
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

    def listar(self, activos=True):
        """Con activos=False devuelve los paquetes ocultos."""
        filas = self.conexion.execute(
            "SELECT * FROM paquete_viaje WHERE paq_activo = ? ORDER BY paq_nombre",
            (int(activos),),
        ).fetchall()
        return [self._a_paquete(fila) for fila in filas]

    def disponibles(self):
        """Paquetes que se pueden reservar: activos, con cupos y que no han empezado."""
        hoy = date.today().isoformat()
        return [p for p in self.listar() if p.cupos > 0 and p.fecha_inicio >= hoy]

    def buscar_por_id(self, paquete_id):
        """Devuelve el PaqueteTuristico, o None si no existe."""
        fila = self.conexion.execute(
            "SELECT * FROM paquete_viaje WHERE paq_id = ?", (paquete_id,)
        ).fetchone()
        return self._a_paquete(fila) if fila else None

    def modificar(self, paquete_id, nombre, fecha_inicio, fecha_termino, cupos, precio,
                  destinos_ids):
        actual = self.buscar_por_id(paquete_id)
        if actual is None:
            raise ValueError("No existe ese paquete.")
        fecha_inicio = _fecha_valida(fecha_inicio)
        fecha_termino = _fecha_valida(fecha_termino)
        nombre = _validar(nombre, fecha_inicio, fecha_termino, cupos, precio, destinos_ids,
                          min(date.today().isoformat(), actual.fecha_inicio))
        self._revisar_destinos(destinos_ids)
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

    def ocultar(self, paquete_id):
        """Eliminación reversible: sus reservas y ventas se conservan."""
        self._cambiar_activo(paquete_id, 0)

    def recuperar(self, paquete_id):
        oculto = self.conexion.execute(
            "SELECT 1 FROM paquete_destino pd JOIN destino d ON d.des_id = pd.des_id "
            "WHERE pd.paq_id = ? AND d.des_activo = 0",
            (paquete_id,),
        ).fetchone()
        if oculto:
            raise ValueError("Primero debes recuperar los destinos de ese paquete.")
        self._cambiar_activo(paquete_id, 1)

    def _cambiar_activo(self, paquete_id, activo):
        with self.conexion:
            cursor = self.conexion.execute(
                "UPDATE paquete_viaje SET paq_activo = ? WHERE paq_id = ?", (activo, paquete_id)
            )
        if cursor.rowcount == 0:
            raise ValueError("No existe ese paquete.")

    def _revisar_destinos(self, destinos_ids):
        """Todos los destinos deben existir y estar activos (no eliminados)."""
        for destino_id in set(destinos_ids):
            fila = self.conexion.execute(
                "SELECT des_activo FROM destino WHERE des_id = ?", (destino_id,)
            ).fetchone()
            if fila is None:
                raise ValueError("Alguno de los destinos no existe.")
            if not fila["des_activo"]:
                raise ValueError("Alguno de los destinos está eliminado: recupéralo primero.")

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
