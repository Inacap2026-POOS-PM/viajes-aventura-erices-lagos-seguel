"""Manejo seguro de contraseñas con bcrypt."""
import bcrypt


def crear_hash(clave: str) -> str:
    return bcrypt.hashpw(clave.encode(), bcrypt.gensalt()).decode()


def clave_correcta(clave: str, hash_guardado: str) -> bool:
    return bcrypt.checkpw(clave.encode(), hash_guardado.encode())
