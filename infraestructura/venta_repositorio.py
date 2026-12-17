"""Ventas de reservas (tablas venta y detalle_venta).
Todas las consultas usan parámetros (?)."""
from datetime import datetime

from dominio.venta import DetalleVenta, Venta

METODOS_PAGO = ("efectivo", "debito", "credito", "transferencia")


class VentaRepositorio:
    def __init__(self, conexion):
        self.conexion = conexion

    def registrar(self, usuario_id, reserva_id, metodo_pago, costos_ids=()):
        """Vende una reserva confirmada. costos_ids son los extras que eligió el cliente."""
        if metodo_pago not in METODOS_PAGO:
            raise ValueError(f"El método de pago debe ser: {', '.join(METODOS_PAGO)}.")
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
        # Todo va en el mismo "with": si algo falla, no queda una venta a medias (rollback).
        with self.conexion:
            # Solo cambia si está confirmada: así no se vende dos veces ni una anulada.
            cursor = self.conexion.execute(
                "UPDATE reserva SET res_estado = 'vendida' "
                "WHERE res_id = ? AND res_estado = 'confirmada'",
                (reserva_id,),
            )
            if cursor.rowcount == 0:
                raise ValueError("Solo se puede vender una reserva confirmada.")
            fila = self.conexion.execute(
                "SELECT r.res_cantidad_personas, p.paq_id, p.paq_nombre, p.paq_precio, "
                "c.cli_nombre || ' ' || c.cli_apellido AS cliente "
                "FROM reserva r "
                "JOIN paquete_viaje p ON p.paq_id = r.paq_id "
                "JOIN cliente c ON c.cli_id = r.cli_id "
                "WHERE r.res_id = ?",
                (reserva_id,),
            ).fetchone()
            personas = fila["res_cantidad_personas"]
            detalles = [DetalleVenta(fila["paq_nombre"], personas, fila["paq_precio"])]
            for costo_id in sorted(set(costos_ids)):
                costo = self.conexion.execute(
                    "SELECT cos_nombre, cos_monto FROM costo_asociado "
                    "WHERE cos_id = ? AND paq_id = ? AND cos_activo = 1",
                    (costo_id, fila["paq_id"]),
                ).fetchone()
                if costo is None:
                    raise ValueError("Ese costo no pertenece al paquete reservado.")
                detalles.append(DetalleVenta(costo["cos_nombre"], personas, costo["cos_monto"]))

            cursor = self.conexion.execute(
                "INSERT INTO venta (res_id, usu_id, ven_fecha_venta, ven_metodo_pago) "
                "VALUES (?, ?, ?, ?)",
                (reserva_id, usuario_id, fecha, metodo_pago),
            )
            venta = Venta(fila["cliente"], fecha, metodo_pago, detalles, id=cursor.lastrowid)
            for d in detalles:
                self.conexion.execute(
                    "INSERT INTO detalle_venta (ven_id, det_descripcion, det_cantidad, "
                    "det_precio_unitario, det_total, det_fecha_emision) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (venta.id, d.descripcion, d.cantidad, d.precio_unitario,
                     d.calcular_total(), fecha),
                )
        return venta
