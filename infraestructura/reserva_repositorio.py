"""Reservas con control de cupos (tablas reserva y paquete_viaje).
Todas las consultas usan parámetros (?)."""
from datetime import datetime

from dominio.reserva import Reserva


class ReservaRepositorio:
    def __init__(self, conexion):
        self.conexion = conexion

    def crear(self, usuario_id, cliente_id, paquete_id, cantidad_personas=1):
        """usuario_id es quien registra la reserva (el agente o administrador)."""
        if not isinstance(cantidad_personas, int) or cantidad_personas < 1:
            raise ValueError("La cantidad de personas debe ser 1 o más.")
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
        # Los dos pasos van en el mismo "with": si algo falla, SQLite deshace
        # tanto el descuento de cupos como la reserva (rollback).
        with self.conexion:
            # Revisa y descuenta en un solo paso: si no alcanzan los cupos,
            # no cambia ninguna fila (rowcount == 0).
            cursor = self.conexion.execute(
                "UPDATE paquete_viaje SET paq_cupos = paq_cupos - ? "
                "WHERE paq_id = ? AND paq_cupos >= ?",
                (cantidad_personas, paquete_id, cantidad_personas),
            )
            if cursor.rowcount == 0:
                raise ValueError("No quedan cupos suficientes para este paquete.")
            cursor = self.conexion.execute(
                "INSERT INTO reserva (usu_id, cli_id, paq_id, res_fecha_reserva, "
                "res_estado, res_cantidad_personas) VALUES (?, ?, ?, ?, 'confirmada', ?)",
                (usuario_id, cliente_id, paquete_id, fecha, cantidad_personas),
            )
        return cursor.lastrowid

    def historial(self):
        filas = self.conexion.execute(
            "SELECT r.res_id, r.res_fecha_reserva, r.res_estado, r.res_cantidad_personas, "
            "c.cli_nombre || ' ' || c.cli_apellido AS cliente, p.paq_nombre AS paquete "
            "FROM reserva r "
            "JOIN cliente c ON c.cli_id = r.cli_id "
            "JOIN paquete_viaje p ON p.paq_id = r.paq_id "
            "ORDER BY r.res_fecha_reserva DESC, r.res_id DESC"
        ).fetchall()
        return [
            Reserva(f["cliente"], f["paquete"], f["res_fecha_reserva"],
                    f["res_cantidad_personas"], f["res_estado"], id=f["res_id"])
            for f in filas
        ]

    def buscar_cliente_por_rut(self, rut):
        return self.conexion.execute(
            "SELECT * FROM cliente WHERE cli_rut = ?", (rut.strip(),)
        ).fetchone()

    def paquetes_con_cupos(self):
        return self.conexion.execute(
            "SELECT paq_id, paq_nombre, paq_fecha_inicio, paq_fecha_termino, paq_cupos "
            "FROM paquete_viaje WHERE paq_cupos > 0 ORDER BY paq_nombre"
        ).fetchall()
