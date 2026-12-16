class Reserva:
    """Reserva de un cliente para un paquete turístico."""

    def __init__(self, cliente, paquete, fecha, estado="confirmada", id=None):
        self.id = id
        self.cliente = cliente
        self.paquete = paquete
        self.fecha = fecha
        self.estado = estado

    def __str__(self):
        return f"{self.fecha} | {self.cliente} | {self.paquete} | {self.estado}"
