"""Guardar y buscar usuarios (tabla usuario). Todas las consultas usan parámetros (?)."""
import re
import secrets

from dominio.usuario import Usuario
from infraestructura.claves import clave_correcta, crear_hash

ROLES_VALIDOS = ("administrador", "agente")
LARGO_MINIMO_CLAVE = 8
# bcrypt no acepta claves de más de 72 bytes (una letra con tilde o ñ ocupa 2 bytes).
LARGO_MAXIMO_CLAVE_BYTES = 72
LARGO_MINIMO_USUARIO = 3
LARGO_MAXIMO_USUARIO = 50

# Hash de una clave al azar. Se usa para comparar cuando el usuario no
# existe, así el programa tarda lo mismo y no delata qué usuarios existen.
_HASH_FALSO = crear_hash(secrets.token_urlsafe(16))


def clave_muy_larga(clave):
    return len(clave.encode()) > LARGO_MAXIMO_CLAVE_BYTES


def problema_de_clave(clave):
    """Devuelve qué le falta a una contraseña nueva, o None si está bien.
    La usan el repositorio, la consola y la ventana: la regla está en un solo lugar."""
    if len(clave) < LARGO_MINIMO_CLAVE:
        return f"La contraseña debe tener al menos {LARGO_MINIMO_CLAVE} caracteres."
    if clave_muy_larga(clave):
        return (f"La contraseña es demasiado larga: máximo {LARGO_MAXIMO_CLAVE_BYTES} "
                "caracteres sin tildes ni ñ.")
    if not any(letra.isalpha() for letra in clave) or not any(c.isdigit() for c in clave):
        return "La contraseña debe tener letras y números (por ejemplo, no solo 12345678)."
    return None


def validar_nombre_usuario(texto):
    """Formato del nombre de usuario: sin espacios ni tildes, para que no haya dos casi iguales."""
    nombre = texto.strip()
    if not LARGO_MINIMO_USUARIO <= len(nombre) <= LARGO_MAXIMO_USUARIO:
        raise ValueError(f"El nombre de usuario debe tener entre {LARGO_MINIMO_USUARIO} y "
                         f"{LARGO_MAXIMO_USUARIO} caracteres.")
    if not re.fullmatch(r"[A-Za-z0-9._-]+", nombre):
        raise ValueError("El nombre de usuario solo puede tener letras sin tildes, números, "
                         "punto, guion y guion bajo (sin espacios).")
    return nombre


def _a_usuario(fila):
    return Usuario(fila["usu_usuario"], fila["usu_rol"], id=fila["usu_id"], agente_id=fila["adv_id"])


class UsuarioRepositorio:
    def __init__(self, conexion):
        self.conexion = conexion

    def crear(self, nombre_usuario, clave, rol, agente_id=None):
        nombre_usuario = self.validar_nombre_nuevo(nombre_usuario)
        if rol not in ROLES_VALIDOS:
            raise ValueError("El rol debe ser administrador o agente.")
        problema = problema_de_clave(clave)
        if problema:
            raise ValueError(problema)

        with self.conexion:
            cursor = self.conexion.execute(
                "INSERT INTO usuario (adv_id, usu_usuario, usu_contrasena, usu_rol) "
                "VALUES (?, ?, ?, ?)",
                (agente_id, nombre_usuario, crear_hash(clave), rol),
            )
        return Usuario(nombre_usuario, rol, id=cursor.lastrowid, agente_id=agente_id)

    def validar_nombre_nuevo(self, texto):
        """Revisa el formato y que no exista otro igual, sin contar mayúsculas:
        si existe "admin", no se puede crear "ADMIN"."""
        nombre = validar_nombre_usuario(texto)
        ocupado = self.conexion.execute(
            "SELECT 1 FROM usuario WHERE lower(usu_usuario) = lower(?)", (nombre,)
        ).fetchone()
        if ocupado:
            raise ValueError("Ese nombre de usuario ya existe.")
        return nombre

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
