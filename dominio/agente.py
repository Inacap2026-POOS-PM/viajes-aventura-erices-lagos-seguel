from dominio.persona import Persona


class AgenteDeViaje(Persona):
    """Empleado de la agencia (tabla agente_ventas). Hereda de Persona, como en el
    diagrama de clases. Un agente tiene una cuenta de Usuario para entrar al sistema
    (usuario.adv_id).

    Por ahora la clase existe para que el código siga el diagrama; la gestión de
    agentes (sueldos y contratos) no se programó en esta entrega.
    """

    def __init__(self, rut, nombre, apellido, correo, telefono, sueldo_base,
                 fecha_inicio, fecha_termino=None, id_empleado=None):
        super().__init__(rut, nombre, apellido, correo, telefono)
        if sueldo_base < 0:
            raise ValueError("El sueldo base no puede ser negativo.")
        self.id_empleado = id_empleado
        self.sueldo_base = sueldo_base
        self.fecha_inicio = fecha_inicio
        self.fecha_termino = fecha_termino

    def describir(self):
        return f"Agente {self.nombre} {self.apellido}, RUT {self.rut}"
