"""Viajes Aventura: programa principal de consola."""
import os
from getpass import getpass

from dotenv import load_dotenv

import pantallas
from entrada import ejecutar_menu
from infraestructura.cliente_repositorio import ClienteRepositorio
from infraestructura.conexion import conectar, crear_tablas
from infraestructura.costo_repositorio import CostoRepositorio
from infraestructura.destino_repositorio import DestinoRepositorio
from infraestructura.paquete_repositorio import PaqueteRepositorio
from infraestructura.reserva_repositorio import ReservaRepositorio
from infraestructura.usuario_repositorio import UsuarioRepositorio
from infraestructura.venta_repositorio import VentaRepositorio

MENSAJE_LOGIN_FALLIDO = "Usuario o contraseña incorrectos."
INTENTOS_MAXIMOS = 3


def crear_primer_administrador(usuarios):
    """Si no hay usuarios, crea el primer administrador con los datos del .env."""
    if usuarios.hay_usuarios():
        return
    usuario = os.getenv("ADMIN_USUARIO")
    clave = os.getenv("ADMIN_CLAVE")
    if not usuario or not clave:
        raise SystemExit(
            "No hay usuarios todavía. Completa ADMIN_USUARIO y ADMIN_CLAVE en el .env "
            "(copia .env.example) y vuelve a ejecutar."
        )
    try:
        usuarios.crear(usuario, clave, "administrador")
    except ValueError as error:
        raise SystemExit(f"ADMIN_USUARIO o ADMIN_CLAVE del .env no sirven: {error} "
                         "Corrígelos y vuelve a ejecutar.")
    print(f"Se creó el primer administrador: {usuario}")


def iniciar_sesion(usuarios):
    for _ in range(INTENTOS_MAXIMOS):
        usuario = input("Usuario: ")
        clave = getpass("Contraseña: ")
        encontrado = usuarios.autenticar(usuario, clave)
        if encontrado:
            print(f"\nBienvenido, {encontrado.describir()}")
            return encontrado
        # Mismo mensaje si el usuario no existe o si la clave está mala.
        print(MENSAJE_LOGIN_FALLIDO)
    print("Demasiados intentos fallidos.")
    return None


def menu(usuario, usuarios, conexion):
    clientes = ClienteRepositorio(conexion)
    destinos = DestinoRepositorio(conexion)
    paquetes = PaqueteRepositorio(conexion)
    costos = CostoRepositorio(conexion)
    reservas = ReservaRepositorio(conexion)
    ventas = VentaRepositorio(conexion)

    opciones = [
        ("Consultar paquetes y destinos",
         lambda: pantallas.consultar_disponibilidad(paquetes, destinos, costos)),
        ("Registrar cliente", lambda: pantallas.registrar_cliente(clientes)),
        ("Hacer una reserva",
         lambda: pantallas.hacer_reserva(usuario, reservas, paquetes, clientes)),
        ("Anular una reserva", lambda: pantallas.anular_reserva(reservas)),
        ("Registrar una venta",
         lambda: pantallas.registrar_venta(usuario, ventas, reservas, costos)),
    ]
    if usuario.es_administrador():
        opciones += [
            ("Administrar destinos", lambda: pantallas.menu_destinos(usuario, destinos)),
            ("Administrar paquetes",
             lambda: pantallas.menu_paquetes(usuario, paquetes, destinos)),
            ("Administrar costos asociados", lambda: pantallas.menu_costos(costos, paquetes)),
            ("Ver historial de reservas", lambda: pantallas.ver_historial(reservas)),
            ("Registrar usuario", lambda: pantallas.registrar_usuario(usuarios)),
        ]
    ejecutar_menu("MENÚ PRINCIPAL", opciones, "Salir")


def main():
    load_dotenv()
    conexion = conectar()
    try:
        crear_tablas(conexion)
        usuarios = UsuarioRepositorio(conexion)
        crear_primer_administrador(usuarios)
        usuario = iniciar_sesion(usuarios)
        if usuario:
            menu(usuario, usuarios, conexion)
    finally:
        conexion.close()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C o Ctrl+Z: se cierra sin mostrar un error técnico. La base se cierra en main().
        print("\nPrograma cerrado.")
