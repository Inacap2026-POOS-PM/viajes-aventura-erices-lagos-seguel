class PaqueteTuristico:
    """Paquete con uno o más destinos (tablas paquete_viaje y paquete_destino)."""

    def __init__(self, nombre, fecha_inicio, fecha_termino, cupos, precio,
                 destinos=None, id=None):
        self.id = id
        self.nombre = nombre
        self.fecha_inicio = fecha_inicio
        self.fecha_termino = fecha_termino
        self.cupos = cupos
        self.precio = precio
        self.destinos = destinos or []  # lista de objetos Destino

    def calcular_costo(self):
        """Costo base del paquete: la suma de los precios de sus destinos (issue #11).
        Nadie lo escribe a mano; el administrador puede usarlo como precio por persona."""
        return sum(destino.precio for destino in self.destinos)

    def __str__(self):
        nombres = ", ".join(destino.nombre for destino in self.destinos)
        return (
            f"[{self.id}] {self.nombre} ({self.fecha_inicio} a {self.fecha_termino}) | "
            f"{nombres} | {self.cupos} cupo(s) | ${self.precio} por persona"
        )
