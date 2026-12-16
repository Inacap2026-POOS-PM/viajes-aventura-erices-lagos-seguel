"""Clase base abstracta de las personas del sistema (Usuario y Cliente)."""
from abc import ABC, abstractmethod


class Persona(ABC):
    def __init__(self, nombre, correo=None):
        self.nombre = nombre
        self.correo = correo

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        if not valor or not str(valor).strip():
            raise ValueError("El nombre no puede estar vacío.")
        self._nombre = str(valor).strip()

    @abstractmethod
    def describir(self) -> str:
        """Cada tipo de persona se describe a su manera (polimorfismo)."""
