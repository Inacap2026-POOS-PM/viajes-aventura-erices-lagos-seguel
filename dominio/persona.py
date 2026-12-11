"""
Esta pestaña contiene la clase persona(abstract) para la herencia
de los empleados y clientes
"""

class Persona:

    def __init__(self, rut, nombre, apellido, correo, telefono):
        
        self.rut = rut
        self.nombre = nombre
        self.apellido = apellido
        self.correo = correo
        self.telefono = telefono

    @property
    def rut(self):
        ...

    @rut.setter
    
    @property
    def nombre(self):