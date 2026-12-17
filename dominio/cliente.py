"""Cliente de la agencia y validación de sus datos."""
import re

from dominio.persona import Persona
from dominio.validaciones import (
    LARGO_CORREO, LARGO_DESCRIPCION, validar_nombre_persona, validar_texto,
)


def validar_rut(texto):
    """Revisa el RUT y lo devuelve siempre igual: sin puntos, sin ceros adelante,
    con guion y K mayúscula. Así 01.234.567-4 y 1234567-4 son el mismo cliente."""
    rut = texto.strip().replace(".", "").upper()
    # re.ASCII: \d acepta solo 0-9 (sin eso también aceptaría dígitos árabes como ٣).
    if not re.fullmatch(r"\d+-[\dK]", rut, re.ASCII):
        raise ValueError("El RUT debe tener el formato 12345678-5.")
    numero, digito = rut.split("-")
    numero = numero.lstrip("0")
    if not 7 <= len(numero) <= 8:
        raise ValueError("El RUT debe tener el formato 12345678-5.")
    # Módulo 11: cada cifra, de derecha a izquierda, se multiplica por 2, 3, 4, 5, 6, 7
    # y se vuelve a empezar en 2.
    suma = sum(int(cifra) * (2 + i % 6) for i, cifra in enumerate(reversed(numero)))
    resto = 11 - suma % 11
    esperado = {11: "0", 10: "K"}.get(resto, str(resto))
    if digito != esperado:
        raise ValueError("El RUT no es válido: revisa el dígito verificador.")
    return f"{numero}-{digito}"


def validar_correo(texto):
    correo = texto.strip()
    formato = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"
    if len(correo) > LARGO_CORREO or ".." in correo or not re.fullmatch(formato, correo):
        raise ValueError("El correo debe tener el formato nombre@ejemplo.cl "
                         f"(máximo {LARGO_CORREO} caracteres).")
    return correo


def validar_telefono(texto):
    telefono = texto.replace(" ", "")
    if not re.fullmatch(r"\+?\d{8,11}", telefono, re.ASCII):
        raise ValueError("El teléfono debe tener entre 8 y 11 números, por ejemplo +56912345678.")
    return telefono


class Cliente(Persona):
    """Persona que reserva y compra paquetes (tabla cliente)."""

    def __init__(self, rut, nombre, apellido, correo, telefono, observaciones="", id=None,
                 validar=True):
        """validar=False solo al leer de la base: esos datos ya se revisaron al guardarlos,
        y una regla nueva no debe impedir abrir un cliente antiguo."""
        if validar:
            rut = validar_rut(rut)
            nombre = validar_nombre_persona(nombre, "el nombre")
            apellido = validar_nombre_persona(apellido, "el apellido")
            correo = validar_correo(correo)
            telefono = validar_telefono(telefono)
            observaciones = validar_texto(observaciones, "las observaciones",
                                          LARGO_DESCRIPCION, obligatorio=False)
        super().__init__(rut, nombre, apellido, correo, telefono)
        self.id = id
        self.observaciones = observaciones

    def describir(self):
        return f"{self.nombre} {self.apellido}, RUT {self.rut}"
