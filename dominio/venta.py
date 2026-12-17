class DetalleVenta:
    """Una línea del recibo: el paquete o un costo asociado (tabla detalle_venta)."""

    def __init__(self, descripcion, cantidad, precio_unitario):
        self.descripcion = descripcion
        self.cantidad = cantidad
        self.precio_unitario = precio_unitario

    def calcular_total(self):
        return self.cantidad * self.precio_unitario


class Venta:
    """Venta de una reserva (tabla venta). Está compuesta por sus detalles."""

    def __init__(self, cliente, fecha_venta, metodo_pago, detalles, id=None):
        self.id = id
        self.cliente = cliente
        self.fecha_venta = fecha_venta
        self.metodo_pago = metodo_pago
        self.detalles = detalles

    def calcular_total(self):
        return sum(detalle.calcular_total() for detalle in self.detalles)

    def generar_recibo(self):
        lineas = [
            f"--- RECIBO N° {self.id} ---",
            f"Fecha: {self.fecha_venta}",
            f"Cliente: {self.cliente}",
        ]
        for d in self.detalles:
            lineas.append(
                f"{d.descripcion}: {d.cantidad} x ${d.precio_unitario} = ${d.calcular_total()}"
            )
        lineas.append(f"TOTAL: ${self.calcular_total()} ({self.metodo_pago})")
        return "\n".join(lineas)
