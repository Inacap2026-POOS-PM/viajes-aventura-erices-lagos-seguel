"""Reservas con control de cupos (tablas reserva y paquete_viaje).
Todas las consultas usan parámetros (?)."""
import sqlite3
from datetime import date, datetime

from dominio.reserva import Reserva


class ReservaRepositorio:
    def __init__(self, conexion):
        self.conexion = conexion

    def crear(self, usuario_id, cliente_id, paquete_id, cantidad_personas=1):
        """usuario_id es quien registra la reserva (el agente o administrador)."""
        # bool es un tipo de int en Python (True == 1), por eso se descarta aparte.
        if (isinstance(cantidad_personas, bool) or not isinstance(cantidad_personas, int)
                or cantidad_personas < 1):
            raise ValueError("La cantidad de personas debe ser 1 o más.")
        try:
            return self._guardar(usuario_id, cliente_id, paquete_id, cantidad_personas)
        except sqlite3.IntegrityError:
            # El cliente o el usuario no existen. SQLite ya deshizo todo (rollback).
            raise ValueError("El cliente o el usuario de la reserva no existe.")

    def _guardar(self, usuario_id, cliente_id, paquete_id, cantidad_personas):
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
        # Los dos pasos van en el mismo "with": si algo falla, SQLite deshace
        # tanto el descuento de cupos como la reserva (rollback).
        with self.conexion:
            # Revisa y descuenta en un solo paso: si no alcanzan los cupos, el paquete
            # está oculto o ya empezó, no cambia ninguna fila (rowcount == 0).
            cursor = self.conexion.execute(
                "UPDATE paquete_viaje SET paq_cupos = paq_cupos - ? "
                "WHERE paq_id = ? AND paq_cupos >= ? "
                "AND paq_activo = 1 AND paq_fecha_inicio >= ?",
                (cantidad_personas, paquete_id, cantidad_personas, date.today().isoformat()),
            )
            if cursor.rowcount == 0:
                raise ValueError("El paquete no está disponible o no quedan cupos suficientes.")
            cursor = self.conexion.execute(
                "INSERT INTO reserva (usu_id, cli_id, paq_id, res_fecha_reserva, "
                "res_estado, res_cantidad_personas) VALUES (?, ?, ?, ?, 'confirmada', ?)",
                (usuario_id, cliente_id, paquete_id, fecha, cantidad_personas),
            )
        return cursor.lastrowid

    def anular(self, reserva_id):
        """Anula una reserva confirmada y devuelve sus cupos al paquete."""
        with self.conexion:
            cursor = self.conexion.execute(
                "UPDATE reserva SET res_estado = 'anulada' "
                "WHERE res_id = ? AND res_estado = 'confirmada'",
                (reserva_id,),
            )
            if cursor.rowcount == 0:
                raise ValueError("Solo se puede anular una reserva confirmada.")
            self.conexion.execute(
                "UPDATE paquete_viaje SET paq_cupos = paq_cupos + "
                "(SELECT res_cantidad_personas FROM reserva WHERE res_id = ?) "
                "WHERE paq_id = (SELECT paq_id FROM reserva WHERE res_id = ?)",
                (reserva_id, reserva_id),
            )

    def historial(self):
        filas = self.conexion.execute(
            "SELECT r.res_id, r.paq_id, r.res_fecha_reserva, r.res_estado, "
            "r.res_cantidad_personas, "
            "c.cli_nombre || ' ' || c.cli_apellido AS cliente, p.paq_nombre AS paquete, "
            "(SELECT SUM(d.det_total) FROM venta v "
            " JOIN detalle_venta d ON d.ven_id = v.ven_id "
            " WHERE v.res_id = r.res_id) AS total "
            "FROM reserva r "
            "JOIN cliente c ON c.cli_id = r.cli_id "
            "JOIN paquete_viaje p ON p.paq_id = r.paq_id "
            "ORDER BY r.res_fecha_reserva DESC, r.res_id DESC"
        ).fetchall()
        return [
            Reserva(f["cliente"], f["paquete"], f["res_fecha_reserva"],
                    f["res_cantidad_personas"], f["res_estado"], id=f["res_id"],
                    paquete_id=f["paq_id"], total_vendido=f["total"])
            for f in filas
        ]

    def confirmadas(self):
        """Reservas que todavía se pueden vender o anular."""
        return [reserva for reserva in self.historial() if reserva.estado == "confirmada"]
