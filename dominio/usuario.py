from dominio.persona import Persona


class Usuario(Persona):
    """Persona que entra al sistema: administrador o agente de ventas.

    No guarda la contraseña: esa queda solo como hash en la base de datos.
    """

    def __init__(self, nombre, correo, usuario, rol, id=None):
        super().__init__(nombre, correo)
        self.id = id
        self.usuario = usuario
        self.rol = rol

    def es_administrador(self):
        return self.rol == "administrador"

    def describir(self):
        return f"{self.nombre} ({self.usuario}), rol {self.rol}"
