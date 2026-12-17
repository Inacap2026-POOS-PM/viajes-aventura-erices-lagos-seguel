"""Reglas para los datos que escribe el usuario (textos y números).

Se revisan al CREAR o MODIFICAR. Lo que ya estaba guardado en la base se lee tal
cual, sin volver a revisarlo: así una regla nueva no deja datos antiguos sin poder
abrirse. Los largos máximos son los del modelo de datos (db/01_esquema.sql).
"""
import unicodedata

LARGO_NOMBRE = 100
LARGO_DESCRIPCION = 1024
LARGO_CORREO = 80
NUMERO_MAXIMO = 999_999_999


def limpiar_espacios(texto):
    """Quita los espacios de los bordes y deja uno solo entre palabras.
    También convierte tabulaciones, saltos de línea y espacios raros en un espacio."""
    return " ".join(str(texto).split())


def validar_texto(texto, campo, maximo=LARGO_NOMBRE, obligatorio=True):
    """Devuelve el texto limpio o lanza ValueError. campo va en minúscula: "el nombre"."""
    limpio = limpiar_espacios(texto)
    if not limpio:
        if obligatorio:
            raise ValueError(f"Falta {campo}.")
        return ""
    if len(limpio) > maximo:
        raise ValueError(f"Revisa {campo}: puede tener máximo {maximo} caracteres.")
    # isprintable() es False para caracteres invisibles o de control (\x00, ​...).
    if not limpio.isprintable():
        raise ValueError(f"Revisa {campo}: tiene caracteres invisibles o no permitidos.")
    if not any(letra.isalnum() for letra in limpio):
        raise ValueError(f"Revisa {campo}: debe tener letras o números.")
    return limpio


def validar_nombre_persona(texto, campo="el nombre"):
    """Nombre o apellido: solo letras (con tildes y ñ), espacios, guion, apóstrofo y punto."""
    limpio = validar_texto(texto, campo)
    permitido = all(letra.isalpha() or letra in " '-." for letra in limpio)
    if not permitido or not limpio[0].isalpha():
        raise ValueError(f"Revisa {campo}: solo puede tener letras, espacios, guion (-) "
                         "y apóstrofo (').")
    return limpio


def validar_entero(valor, campo, minimo=0, maximo=NUMERO_MAXIMO):
    """Para precios, montos y cupos. campo va con mayúscula: "El precio"."""
    # bool es un tipo de int en Python (True == 1), por eso se descarta aparte.
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise ValueError(f"{campo} debe ser un número entero.")
    if valor < minimo:
        if minimo == 0:
            raise ValueError(f"{campo} no puede ser negativo.")
        raise ValueError(f"{campo} debe ser al menos {minimo}.")
    if valor > maximo:
        raise ValueError(f"{campo} no puede ser mayor que {maximo}.")
    return valor


def mismo_nombre(a, b):
    """True si dos nombres son iguales sin contar mayúsculas, tildes ni espacios extra:
    "Chiloé" y "  chiloe" son el mismo destino."""
    def normalizar(texto):
        sin_tildes = "".join(letra for letra in unicodedata.normalize("NFD", texto)
                             if not unicodedata.combining(letra))
        return limpiar_espacios(sin_tildes).casefold()
    return normalizar(a) == normalizar(b)
