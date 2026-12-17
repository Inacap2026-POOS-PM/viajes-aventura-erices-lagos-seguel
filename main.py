"""Viajes Aventura: programa principal de consola."""
import os
from getpass import getpass

from dotenv import load_dotenv

from infraestructura.conexion import conectar, crear_tablas
from infraestructura.destino_repositorio import DestinoRepositorio
from infraestructura.paquete_repositorio import PaqueteRepositorio
from infraestructura.reserva_repositorio import ReservaRepositorio
from infraestructura.usuario_repositorio import UsuarioRepositorio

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
    usuarios.crear(usuario, clave, "administrador")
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


def registrar_usuario(usuarios):
    usuario = input("Nombre de usuario: ")
    rol = input("Rol (administrador/agente): ").strip().lower()
    clave = getpass("Contraseña: ")
    if getpass("Repite la contraseña: ") != clave:
        print("Las contraseñas no coinciden.")
        return
    try:
        nuevo = usuarios.crear(usuario, clave, rol)
        print(f"Usuario creado: {nuevo.describir()}")
    except ValueError as error:
        print(error)


def hacer_reserva(usuario, reservas):
    paquetes = reservas.paquetes_con_cupos()
    if not paquetes:
        print("No hay paquetes con cupos disponibles.")
        return
    for p in paquetes:
        print(
            f"[{p['paq_id']}] {p['paq_nombre']} "
            f"({p['paq_fecha_inicio']} a {p['paq_fecha_termino']}), cupos: {p['paq_cupos']}"
        )
    texto = input("Número del paquete: ").strip()
    if not texto.isdigit():
        print("Debes ingresar un número.")
        return
    cliente = reservas.buscar_cliente_por_rut(input("RUT del cliente: "))
    if cliente is None:
        print("No existe un cliente con ese RUT.")
        return
    personas = input("Cantidad de personas: ").strip()
    if not personas.isdigit() or int(personas) < 1:
        print("La cantidad de personas debe ser un número mayor que 0.")
        return
    try:
        reservas.crear(usuario.id, cliente["cli_id"], int(texto), int(personas))
        print("Reserva guardada.")
    except ValueError as error:
        print(error)


def ver_historial(reservas):
    historial = reservas.historial()
    if not historial:
        print("Todavía no hay reservas.")
    for reserva in historial:
        print(reserva)

def pedir_texto(mensaje):
    while True:
        texto = input(mensaje).strip()
        if texto:
            return texto
        print("Este campo no puede estar vacio")

def pedir_monto(mensaje):
    while True:
        try:
            monto = int(input(mensaje))
        except ValueError:
            print("Ingrese un numero entero, sin puntos ni comas")
            continue
        if monto >=0:
            return monto
        print("El monto no puede ser negativo")

def ingresar_destino(usuario, destinos):
    nombre = pedir_texto("Nombre del destino: ")
    descripcion = pedir_texto("Descripción: ")
    precio = pedir_monto("Precio del destino: ")
    try:
        destinos.crear(usuario.id, nombre, descripcion, precio)
    except ValueError as error:
        print(error)
        return

    print("\nDestinos registrados:")
    for destino in destinos.listar():
        print(destino)


def ingresar_paquete(usuario, paquetes, destinos):
    disponibles = destinos.listar()
    if not disponibles:
        print("Primero debes ingresar al menos un destino.")
        return
    for destino in disponibles:
        print(destino)
    texto = pedir_texto("Números de los destinos, separados por coma: ")
    try:
        destinos_ids = [int(numero) for numero in texto.split(",")]
    except ValueError:
        print("Debes ingresar solo números separados por coma.")
        return

    nombre = pedir_texto("Nombre del paquete: ")
    fecha_inicio = pedir_texto("Fecha de inicio (AAAA-MM-DD): ")
    fecha_termino = pedir_texto("Fecha de término (AAAA-MM-DD): ")
    cupos = pedir_monto("Cupos disponibles: ")
    precio = pedir_monto("Valor del paquete: ")
    costos_asociados = pedir_monto("Costos asociados: ")
    try:
        paquetes.crear(usuario.id, nombre, fecha_inicio, fecha_termino, cupos,
                       precio + costos_asociados, destinos_ids)
    except ValueError as error:
        print(error)
        return

    print("\nPaquetes registrados:")
    for paquete in paquetes.listar():
        print(paquete)


def menu(usuario, usuarios, reservas, destinos, paquetes):
    opciones = {"1": ("Hacer una reserva", lambda: hacer_reserva(usuario, reservas))}
    if usuario.es_administrador():
        opciones["2"] = ("Registrar usuario", lambda: registrar_usuario(usuarios))
        opciones["3"] = ("Ver historial de reservas", lambda: ver_historial(reservas))
        opciones["4"] = ("Ingresar destino", lambda: ingresar_destino(usuario, destinos))
        opciones["5"] = ("Ingresar paquete", lambda: ingresar_paquete(usuario, paquetes, destinos))
    while True:
        print()
        for clave, (texto, _) in opciones.items():
            print(f"{clave}. {texto}")
        print("0. Salir")
        eleccion = input("Opción: ").strip()
        if eleccion == "0":
            break
        if eleccion in opciones:
            opciones[eleccion][1]()
        else:
            print("Opción no válida.")


def main():
    load_dotenv()
    conexion = conectar()
    try:
        crear_tablas(conexion)
        usuarios = UsuarioRepositorio(conexion)
        reservas = ReservaRepositorio(conexion)
        destinos = DestinoRepositorio(conexion)
        paquetes = PaqueteRepositorio(conexion)
        crear_primer_administrador(usuarios)
        usuario = iniciar_sesion(usuarios)
        if usuario:
            menu(usuario, usuarios, reservas, destinos, paquetes)
    finally:
        conexion.close()


if __name__ == "__main__":
    main()