"""Reservas con control de cupos. Todas las consultas usan parámetros (?)."""
from datetime import datetime

from dominio.reserva import Reserva


class ReservaRepositorio:
    def __init__(self, conexion):
        self.conexion = conexion

    def crear(self, cliente_id, paquete_id):
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
        # Todo dentro del mismo "with": si algo falla, SQLite deshace
        # tanto el descuento del cupo como la reserva (rollback).
        with self.conexion:
            cursor = self.conexion.execute(
                "UPDATE paquete SET cupos = cupos - 1 WHERE id = ? AND cupos > 0",
                (paquete_id,),
            )
            if cursor.rowcount == 0:
                raise ValueError("No quedan cupos para este paquete.")
            cursor = self.conexion.execute(
                "INSERT INTO reserva (fecha, estado, cliente_id, paquete_id) "
                "VALUES (?, 'confirmada', ?, ?)",
                (fecha, cliente_id, paquete_id),
            )
        return cursor.lastrowid

    def historial(self):
        filas = self.conexion.execute(
            "SELECT r.id, r.fecha, r.estado, c.nombre AS cliente, p.nombre AS paquete "
            "FROM reserva r "
            "JOIN cliente c ON c.id = r.cliente_id "
            "JOIN paquete p ON p.id = r.paquete_id "
            "ORDER BY r.fecha DESC, r.id DESC"
        ).fetchall()
        return [
            Reserva(f["cliente"], f["paquete"], f["fecha"], f["estado"], id=f["id"])
            for f in filas
        ]

    def buscar_cliente_por_rut(self, rut):
        return self.conexion.execute(
            "SELECT * FROM cliente WHERE rut = ?", (rut.strip(),)
        ).fetchone()

    def paquetes_con_cupos(self):
        return self.conexion.execute(
            "SELECT id, nombre, fecha_inicio, fecha_fin, cupos FROM paquete "
            "WHERE cupos > 0 ORDER BY nombre"
        ).fetchall()
