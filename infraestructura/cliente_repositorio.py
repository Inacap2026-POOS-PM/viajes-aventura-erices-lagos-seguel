"""Guardar y buscar clientes (tabla cliente). Todas las consultas usan parámetros (?)."""
import sqlite3

from dominio.cliente import Cliente, validar_rut


class ClienteRepositorio:
    def __init__(self, conexion):
        self.conexion = conexion

    def crear(self, rut, nombre, apellido, correo, telefono, observaciones=""):
        # La clase Cliente valida los datos y lanza ValueError si algo está mal.
        cliente = Cliente(rut, nombre, apellido, correo, telefono, observaciones)
        if self.buscar_por_rut(cliente.rut) is not None:
            raise ValueError("Ya existe un cliente con ese RUT.")
        try:
            with self.conexion:
                cursor = self.conexion.execute(
                    "INSERT INTO cliente (cli_rut, cli_nombre, cli_apellido, cli_correo, "
                    "cli_telefono, cli_observaciones) VALUES (?, ?, ?, ?, ?, ?)",
                    (cliente.rut, cliente.nombre, cliente.apellido, cliente.correo,
                     cliente.telefono, cliente.observaciones),
                )
        except sqlite3.IntegrityError:
            raise ValueError("Ya existe un cliente con ese RUT.")
        cliente.id = cursor.lastrowid
        return cliente

    def buscar_por_rut(self, rut):
        """Devuelve el Cliente, o None si no existe."""
        rut = validar_rut(rut)
        # Antes un RUT se podía guardar con un cero adelante (01234567-4); también se busca así.
        fila = self.conexion.execute(
            "SELECT * FROM cliente WHERE cli_rut IN (?, ?)", (rut, "0" + rut)
        ).fetchone()
        if fila is None:
            return None
        # validar=False: los datos guardados se leen tal cual (ver dominio/validaciones.py).
        return Cliente(fila["cli_rut"], fila["cli_nombre"], fila["cli_apellido"],
                       fila["cli_correo"], fila["cli_telefono"],
                       fila["cli_observaciones"] or "", id=fila["cli_id"], validar=False)
