from dominio.persona import Persona


class Cliente(Persona):
    """Persona que compra o reserva un paquete turístico."""

    def __init__(self, rut, nombre, correo=None, id=None):
        super().__init__(nombre, correo)
        self.id = id
        self.rut = rut

    def describir(self):
        return f"Cliente {self.nombre}, RUT {self.rut}"
