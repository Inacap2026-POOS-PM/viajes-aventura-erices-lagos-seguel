"""Cliente de la agencia y validación de sus datos."""
import re

from dominio.persona import Persona


def validar_rut(texto):
    """Revisa el RUT y lo devuelve siempre igual: sin puntos, con guion y K mayúscula."""
    rut = texto.strip().replace(".", "").upper()
    if not re.fullmatch(r"[0-9]{7,8}-[0-9K]", rut):
        raise ValueError("El RUT debe tener el formato 12345678-5.")
    numero, digito = rut.split("-")
    # Módulo 11: cada cifra, de derecha a izquierda, se multiplica por 2, 3, 4, 5, 6, 7
    # y se vuelve a empezar en 2.
    suma = sum(int(cifra) * (2 + i % 6) for i, cifra in enumerate(reversed(numero)))
    resto = 11 - suma % 11
    esperado = {11: "0", 10: "K"}.get(resto, str(resto))
    if digito != esperado:
        raise ValueError("El RUT no es válido: revisa el dígito verificador.")
    return rut


def validar_correo(texto):
    correo = texto.strip()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s.]+", correo):
        raise ValueError("El correo debe tener el formato nombre@ejemplo.cl.")
    return correo


def validar_telefono(texto):
    telefono = texto.replace(" ", "")
    if not re.fullmatch(r"\+?[0-9]{8,11}", telefono):
        raise ValueError("El teléfono debe tener entre 8 y 11 números, por ejemplo +56912345678.")
    return telefono


class Cliente(Persona):
    """Persona que reserva y compra paquetes (tabla cliente)."""

    def __init__(self, rut, nombre, apellido, correo, telefono, observaciones="", id=None):
        if not apellido.strip():
            raise ValueError("El apellido no puede estar vacío.")
        super().__init__(validar_rut(rut), nombre, apellido.strip(),
                         validar_correo(correo), validar_telefono(telefono))
        self.id = id
        self.observaciones = observaciones

    def describir(self):
        return f"{self.nombre} {self.apellido}, RUT {self.rut}"
