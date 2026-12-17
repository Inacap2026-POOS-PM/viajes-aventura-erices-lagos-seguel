class CostoAsociado:
    """Extra opcional de un paquete, por ejemplo un seguro (tabla costo_asociado)."""

    def __init__(self, paquete_id, nombre, monto, activo=True, id=None):
        self.id = id
        self.paquete_id = paquete_id
        self.nombre = nombre
        self.monto = monto  # valor por persona
        self.activo = activo

    def __str__(self):
        return f"[{self.id}] {self.nombre} | ${self.monto} por persona"
