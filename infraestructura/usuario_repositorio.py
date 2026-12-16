"""Guardar y buscar usuarios. Todas las consultas usan parámetros (?)."""
import secrets

from dominio.usuario import Usuario
from infraestructura.claves import clave_correcta, crear_hash

ROLES_VALIDOS = ("administrador", "agente")
LARGO_MINIMO_CLAVE = 8

# Hash de una clave al azar. Se usa para comparar cuando el usuario no
# existe, así el programa tarda lo mismo y no delata qué usuarios existen.
_HASH_FALSO = crear_hash(secrets.token_urlsafe(16))


class UsuarioRepositorio:
    def __init__(self, conexion):
        self.conexion = conexion

    def crear(self, nombre, usuario, clave, rol, correo=None):
        nombre, usuario = nombre.strip(), usuario.strip()
        if not nombre or not usuario:
            raise ValueError("El nombre y el usuario son obligatorios.")
        if rol not in ROLES_VALIDOS:
            raise ValueError("El rol debe ser administrador o agente.")
        if len(clave) < LARGO_MINIMO_CLAVE:
            raise ValueError(
                f"La contraseña debe tener al menos {LARGO_MINIMO_CLAVE} caracteres."
            )
        if self.buscar_por_usuario(usuario) is not None:
            raise ValueError("Ese nombre de usuario ya existe.")

        with self.conexion:
            cursor = self.conexion.execute(
                "INSERT INTO usuario (nombre, usuario, correo, password_hash, rol) "
                "VALUES (?, ?, ?, ?, ?)",
                (nombre, usuario, correo, crear_hash(clave), rol),
            )
        return Usuario(nombre, correo, usuario, rol, id=cursor.lastrowid)

    def buscar_por_usuario(self, usuario):
        fila = self.conexion.execute(
            "SELECT * FROM usuario WHERE usuario = ?", (usuario,)
        ).fetchone()
        return fila

    def hay_usuarios(self):
        fila = self.conexion.execute("SELECT COUNT(*) FROM usuario").fetchone()
        return fila[0] > 0

    def autenticar(self, usuario, clave):
        """Devuelve el Usuario si los datos son correctos, o None si no."""
        fila = self.buscar_por_usuario(usuario.strip())
        hash_a_comparar = fila["password_hash"] if fila else _HASH_FALSO
        if clave_correcta(clave, hash_a_comparar) and fila is not None:
            return Usuario(
                fila["nombre"], fila["correo"], fila["usuario"], fila["rol"], id=fila["id"]
            )
        return None
