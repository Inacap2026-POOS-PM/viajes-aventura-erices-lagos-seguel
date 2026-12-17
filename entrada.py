"""Pedir datos por consola. Si un dato está mal, se avisa y se pide de nuevo."""
import sqlite3
from datetime import datetime
from getpass import getpass

from dominio.validaciones import NUMERO_MAXIMO
from infraestructura.usuario_repositorio import problema_de_clave

PALABRA_CANCELAR = "cancelar"


class Cancelado(Exception):
    """El usuario escribió "cancelar" mientras ingresaba un dato."""


def pedir_texto(mensaje, actual=None, opcional=False):
    """Pide un texto. Si hay un valor actual, Enter lo conserva."""
    if actual is not None:
        mensaje = f"{mensaje}[{actual}] "
    while True:
        texto = input(mensaje).strip()
        if texto.lower() == PALABRA_CANCELAR:
            raise Cancelado
        if texto:
            return texto
        if actual is not None:
            return str(actual)
        if opcional:
            return ""
        print("Este campo no puede estar vacío.")


def pedir_validado(mensaje, validar, actual=None, opcional=False):
    """Pide un texto hasta que la función validar no lance ValueError.
    Si hay un valor actual, Enter lo conserva (y también se revisa)."""
    while True:
        try:
            return validar(pedir_texto(mensaje, actual, opcional))
        except ValueError as error:
            print(error)


def pedir_entero(mensaje, minimo=0, maximo=NUMERO_MAXIMO, actual=None):
    while True:
        try:
            numero = int(pedir_texto(mensaje, actual))
        except ValueError:
            print("Ingresa un número entero, sin puntos ni símbolos.")
            continue
        if minimo <= numero <= maximo:
            return numero
        print(f"El número debe estar entre {minimo} y {maximo}.")


def pedir_fecha(mensaje, desde, actual=None):
    """Devuelve la fecha como AAAA-MM-DD. No acepta una anterior a "desde"."""
    while True:
        try:
            texto = pedir_texto(mensaje, actual)
            fecha = datetime.strptime(texto, "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError:
            print("La fecha debe existir y tener el formato AAAA-MM-DD, por ejemplo 2027-01-10.")
            continue
        if fecha >= desde:
            return fecha
        print(f"La fecha no puede ser anterior a {desde}.")


def pedir_opcion(mensaje, validas):
    while True:
        texto = pedir_texto(mensaje).lower()
        if texto in validas:
            return texto
        print(f"Debes escribir una de estas opciones: {', '.join(validas)}.")


def confirmar(pregunta):
    """Sigue si la respuesta es "s"; con "n" cancela la operación."""
    if pedir_opcion(f"{pregunta} (s/n): ", ("s", "n")) == "n":
        raise Cancelado


def elegir(mensaje, objetos):
    """Muestra una lista de objetos y devuelve el que se elige por su número (id)."""
    for objeto in objetos:
        print(objeto)
    por_id = {objeto.id: objeto for objeto in objetos}
    while True:
        numero = pedir_entero(mensaje)
        if numero in por_id:
            return por_id[numero]
        print("Ese número no está en la lista.")


def elegir_varios(mensaje, objetos, actual=None, opcional=False):
    """Igual que elegir, pero acepta varios números separados por coma."""
    for objeto in objetos:
        print(objeto)
    por_id = {objeto.id: objeto for objeto in objetos}
    while True:
        texto = pedir_texto(mensaje, actual, opcional)
        if not texto:
            return []
        try:
            numeros = [int(numero) for numero in texto.split(",")]
        except ValueError:
            print("Ingresa solo números separados por coma, por ejemplo: 1,2")
            continue
        malos = [str(numero) for numero in numeros if numero not in por_id]
        if malos:
            print(f"No está en la lista: {', '.join(malos)}")
            continue
        return [por_id[numero] for numero in dict.fromkeys(numeros)]  # sin repetidos


def pedir_clave_nueva():
    while True:
        clave = getpass("Contraseña: ")
        problema = problema_de_clave(clave)
        if problema:
            print(problema)
        elif getpass("Repite la contraseña: ") != clave:
            print("Las contraseñas no coinciden. Escríbelas de nuevo.")
        else:
            return clave


def avisar_cancelar():
    print(f'(Escribe "{PALABRA_CANCELAR}" en cualquier dato para volver al menú)')


def ejecutar_menu(titulo, opciones, texto_salir):
    """opciones es una lista de pares (texto, función). Repite hasta elegir 0."""
    while True:
        print(f"\n--- {titulo} ---")
        for numero, (texto, _) in enumerate(opciones, start=1):
            print(f"{numero}. {texto}")
        print(f"0. {texto_salir}")
        eleccion = input("Opción: ").strip()
        if eleccion == "0":
            return
        funciones = {str(n): funcion for n, (_, funcion) in enumerate(opciones, start=1)}
        if eleccion not in funciones:
            print("Opción no válida.")
            continue
        try:
            funciones[eleccion]()
        except Cancelado:
            print("Operación cancelada. No se guardó nada.")
        except ValueError as error:
            # Los repositorios avisan con ValueError cuando una regla no se cumple.
            print(error)
        except sqlite3.Error:
            # Por ejemplo, la base está abierta en otro programa. SQLite ya deshizo
            # lo que estaba a medias, así que no queda nada guardado a medias.
            print("No se pudo usar la base de datos (puede estar abierta en otro programa). "
                  "No se guardó nada; intenta de nuevo.")
