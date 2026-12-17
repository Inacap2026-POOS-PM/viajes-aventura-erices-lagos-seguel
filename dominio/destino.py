class Destino:
    """Lugar que se puede incluir en un paquete turístico (tabla destino)."""

    def __init__(self, nombre, descripcion, precio, id=None):
        self.id = id
        self.nombre = nombre
        self.descripcion = descripcion
        self.precio = precio

    def __str__(self):
        return f"[{self.id}] {self.nombre}: {self.descripcion} | ${self.precio}"
