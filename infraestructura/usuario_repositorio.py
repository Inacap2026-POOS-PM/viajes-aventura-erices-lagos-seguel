"""Guardar y buscar usuarios (tabla usuario). Todas las consultas usan parámetros (?)."""
import secrets

from dominio.usuario import Usuario
from infraestructura.claves import clave_correcta, crear_hash

ROLES_VALIDOS = ("administrador", "agente")
LARGO_MINIMO_CLAVE = 8
# bcrypt no acepta claves de más de 72 bytes (una letra con tilde o ñ ocupa 2 bytes).
LARGO_MAXIMO_CLAVE_BYTES = 72

# Hash de una clave al azar. Se usa para comparar cuando el usuario no
# existe, así el programa tarda lo mismo y no delata qué usuarios existen.
_HASH_FALSO = crear_hash(secrets.token_urlsafe(16))


def clave_muy_larga(clave):
    return len(clave.encode()) > LARGO_MAXIMO_CLAVE_BYTES


def _a_usuario(fila):
    return Usuario(fila["usu_usuario"], fila["usu_rol"], id=fila["usu_id"], agente_id=fila["adv_id"])


class UsuarioRepositorio:
    def __init__(self, conexion):
        self.conexion = conexion

    def crear(self, nombre_usuario, clave, rol, agente_id=None):
        nombre_usuario = nombre_usuario.strip()
        if not nombre_usuario:
            raise ValueError("El nombre de usuario es obligatorio.")
        if rol not in ROLES_VALIDOS:
            raise ValueError("El rol debe ser administrador o agente.")
        if len(clave) < LARGO_MINIMO_CLAVE:
            raise ValueError(
                f"La contraseña debe tener al menos {LARGO_MINIMO_CLAVE} caracteres."
            )
        if clave_muy_larga(clave):
            raise ValueError(
                f"La contraseña es demasiado larga: máximo {LARGO_MAXIMO_CLAVE_BYTES} "
                "caracteres sin tildes ni ñ."
            )
        if self.buscar_por_usuario(nombre_usuario) is not None:
            raise ValueError("Ese nombre de usuario ya existe.")

        with self.conexion:
            cursor = self.conexion.execute(
                "INSERT INTO usuario (adv_id, usu_usuario, usu_contrasena, usu_rol) "
                "VALUES (?, ?, ?, ?)",
                (agente_id, nombre_usuario, crear_hash(clave), rol),
            )
        return Usuario(nombre_usuario, rol, id=cursor.lastrowid, agente_id=agente_id)

    def buscar_por_usuario(self, nombre_usuario):
        return self.conexion.execute(
            "SELECT * FROM usuario WHERE usu_usuario = ?", (nombre_usuario,)
        ).fetchone()

    def hay_usuarios(self):
        fila = self.conexion.execute("SELECT COUNT(*) FROM usuario").fetchone()
        return fila[0] > 0

    def autenticar(self, nombre_usuario, clave):
        """Devuelve el Usuario si los datos son correctos, o None si no."""
        fila = self.buscar_por_usuario(nombre_usuario.strip())
        hash_a_comparar = fila["usu_contrasena"] if fila else _HASH_FALSO
        if clave_muy_larga(clave):
            # Ninguna clave guardada puede ser tan larga, así que no es correcta. Igual se
            # compara algo para que tarde lo mismo y se muestre el mensaje de siempre.
            clave_correcta("", hash_a_comparar)
            return None
        if clave_correcta(clave, hash_a_comparar) and fila is not None:
            return _a_usuario(fila)
        return None
