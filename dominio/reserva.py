class Reserva:
    """Reserva de un cliente para un paquete turístico (tabla reserva)."""

    def __init__(self, cliente, paquete, fecha_reserva, cantidad_personas,
                 estado="confirmada", id=None):
        self.id = id
        self.cliente = cliente
        self.paquete = paquete
        self.fecha_reserva = fecha_reserva
        self.cantidad_personas = cantidad_personas
        self.estado = estado

    def __str__(self):
        return (
            f"{self.fecha_reserva} | {self.cliente} | {self.paquete} | "
            f"{self.cantidad_personas} persona(s) | {self.estado}"
        )
