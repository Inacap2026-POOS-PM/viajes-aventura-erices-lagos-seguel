"""
Esta pestaña contiene la clase persona(abstract) para la herencia
de los empleados y clientes
"""
from abc import ABC, abstractmethod


class Persona(ABC):

    def __init__(self, rut, nombre, apellido, correo, telefono):

        self.rut = rut
        self.nombre = nombre
        self.apellido = apellido
        self.correo = correo
        self.telefono = telefono

    @property
    def rut(self):
        return self._rut

    @rut.setter
    def rut(self, valor):
        if not valor or not str(valor).strip():
            raise ValueError("El RUT no puede estar vacío.")
        self._rut = str(valor).strip()

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        if not valor or not str(valor).strip():
            raise ValueError("El nombre no puede estar vacío.")
        self._nombre = str(valor).strip()

    @abstractmethod
    def describir(self):
        """Cada clase hija (cliente, agente) se describe a su manera."""
