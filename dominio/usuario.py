class Usuario:
    """Cuenta para entrar al sistema: administrador o agente de ventas.

    Sigue el diagrama de clases del grupo (docs/05_clases.md): Usuario no hereda
    de Persona; los datos personales están en el agente de ventas (adv_id).
    No guarda la contraseña: esa queda solo como hash en la base de datos.
    """

    def __init__(self, nombre_usuario, rol, id=None, agente_id=None):
        self.id = id
        self.nombre_usuario = nombre_usuario
        self.rol = rol
        self.agente_id = agente_id

    def es_administrador(self):
        return self.rol == "administrador"

    def describir(self):
        return f"{self.nombre_usuario}, rol {self.rol}"
