class Reserva:
    """Reserva de un cliente para un paquete turístico (tabla reserva).

    Estados: confirmada, anulada o vendida.
    """

    def __init__(self, cliente, paquete, fecha_reserva, cantidad_personas,
                 estado="confirmada", id=None, paquete_id=None, total_vendido=None):
        self.id = id
        self.cliente = cliente
        self.paquete = paquete
        self.paquete_id = paquete_id
        self.fecha_reserva = fecha_reserva
        self.cantidad_personas = cantidad_personas
        self.estado = estado
        self.total_vendido = total_vendido  # None si todavía no se vende

    def __str__(self):
        texto = (
            f"[{self.id}] {self.fecha_reserva} | {self.cliente} | {self.paquete} | "
            f"{self.cantidad_personas} persona(s) | {self.estado}"
        )
        if self.total_vendido is not None:
            texto += f" | total ${self.total_vendido}"
        return texto
