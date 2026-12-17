"""Viajes Aventura: programa principal de consola."""
import os
from datetime import datetime
from getpass import getpass

from dotenv import load_dotenv

from infraestructura.conexion import conectar, crear_tablas
from infraestructura.destino_repositorio import DestinoRepositorio
from infraestructura.paquete_repositorio import PaqueteRepositorio
from infraestructura.reserva_repositorio import ReservaRepositorio
from infraestructura.usuario_repositorio import (
    LARGO_MINIMO_CLAVE, ROLES_VALIDOS, UsuarioRepositorio,
)

MENSAJE_LOGIN_FALLIDO = "Usuario o contraseña incorrectos."
INTENTOS_MAXIMOS = 3
PALABRA_CANCELAR = "cancelar"


class Cancelado(Exception):
    """El usuario escribió "cancelar" mientras ingresaba un dato."""


def pedir_texto(mensaje):
    """Repite la pregunta hasta recibir un texto que no esté vacío."""
    while True:
        texto = input(mensaje).strip()
        if texto.lower() == PALABRA_CANCELAR:
            raise Cancelado
        if texto:
            return texto
        print("Este campo no puede estar vacío.")


def pedir_entero(mensaje, minimo=0, maximo=None):
    while True:
        try:
            numero = int(pedir_texto(mensaje))
        except ValueError:
            print("Ingresa un número entero, sin puntos ni símbolos.")
            continue
        if numero < minimo:
            print(f"El número debe ser {minimo} o más.")
        elif maximo is not None and numero > maximo:
            print(f"El número no puede ser mayor que {maximo}.")
        else:
            return numero


def pedir_fecha(mensaje, desde=None):
    """Devuelve la fecha como AAAA-MM-DD. Si hay "desde", no acepta una anterior."""
    while True:
        try:
            fecha = datetime.strptime(pedir_texto(mensaje), "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError:
            print("La fecha debe existir y tener el formato AAAA-MM-DD, por ejemplo 2027-01-10.")
            continue
        if desde is not None and fecha < desde:
            print(f"La fecha no puede ser anterior a {desde}.")
            continue
        return fecha


def pedir_destinos(mensaje, ids_validos):
    """Pide uno o más números de destino y revisa que todos existan."""
    while True:
        try:
            elegidos = [int(numero) for numero in pedir_texto(mensaje).split(",")]
        except ValueError:
            print("Ingresa solo números separados por coma, por ejemplo: 1,2")
            continue
        malos = [str(numero) for numero in elegidos if numero not in ids_validos]
        if malos:
            print(f"No existe el destino: {', '.join(malos)}")
            continue
        return elegidos


def pedir_clave_nueva():
    while True:
        clave = getpass("Contraseña: ")
        if len(clave) < LARGO_MINIMO_CLAVE:
            print(f"La contraseña debe tener al menos {LARGO_MINIMO_CLAVE} caracteres.")
        elif getpass("Repite la contraseña: ") != clave:
            print("Las contraseñas no coinciden. Escríbelas de nuevo.")
        else:
            return clave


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
    while True:
        usuario = pedir_texto("Nombre de usuario: ")
        if usuarios.buscar_por_usuario(usuario) is None:
            break
        print("Ese nombre de usuario ya existe.")
    while True:
        rol = pedir_texto("Rol (administrador/agente): ").lower()
        if rol in ROLES_VALIDOS:
            break
        print("El rol debe ser administrador o agente.")
    clave = pedir_clave_nueva()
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
    cupos = {p["paq_id"]: p["paq_cupos"] for p in paquetes}
    while True:
        paquete_id = pedir_entero("Número del paquete: ", minimo=1)
        if paquete_id in cupos:
            break
        print("Ese paquete no está en la lista.")
    while True:
        cliente = reservas.buscar_cliente_por_rut(pedir_texto("RUT del cliente: "))
        if cliente is not None:
            break
        print("No existe un cliente con ese RUT.")
    personas = pedir_entero("Cantidad de personas: ", minimo=1, maximo=cupos[paquete_id])
    try:
        reservas.crear(usuario.id, cliente["cli_id"], paquete_id, personas)
        print("Reserva guardada.")
    except ValueError as error:
        print(error)


def ver_historial(reservas):
    historial = reservas.historial()
    if not historial:
        print("Todavía no hay reservas.")
    for reserva in historial:
        print(reserva)


def ingresar_destino(usuario, destinos):
    nombre = pedir_texto("Nombre del destino: ")
    descripcion = pedir_texto("Descripción: ")
    precio = pedir_entero("Precio del destino: ")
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
    destinos_ids = pedir_destinos(
        "Números de los destinos, separados por coma: ",
        [destino.id for destino in disponibles],
    )
    nombre = pedir_texto("Nombre del paquete: ")
    fecha_inicio = pedir_fecha("Fecha de inicio (AAAA-MM-DD): ")
    fecha_termino = pedir_fecha("Fecha de término (AAAA-MM-DD): ", desde=fecha_inicio)
    cupos = pedir_entero("Cupos disponibles: ", minimo=1)
    precio = pedir_entero("Valor del paquete: ")
    costos_asociados = pedir_entero("Costos asociados: ")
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
            print(f'(Escribe "{PALABRA_CANCELAR}" para volver al menú)')
            try:
                opciones[eleccion][1]()
            except Cancelado:
                print("Operación cancelada. No se guardó nada.")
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
