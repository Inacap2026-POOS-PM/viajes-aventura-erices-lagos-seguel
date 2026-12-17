"""Viajes Aventura: interfaz gráfica (ventanas). Se abre con: python interfaz.py

Usa las mismas clases, repositorios y base de datos (agencia.db) que la versión de
consola (main.py). Las dos se pueden usar; lo que se guarda en una se ve en la otra.
"""
import tkinter as tk
from tkinter import messagebox

from dotenv import load_dotenv

from gui.ventana import Aplicacion
from infraestructura.conexion import conectar, crear_tablas
from infraestructura.usuario_repositorio import UsuarioRepositorio
from main import crear_primer_administrador


def nitidez_en_windows():
    """Sin esto, Windows agranda la ventana y las letras se ven borrosas."""
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass  # no es Windows o es una versión antigua: no pasa nada


def main():
    load_dotenv()
    nitidez_en_windows()
    conexion = conectar()
    try:
        crear_tablas(conexion)
        # Igual que en la consola: si no hay usuarios, crea el administrador del .env.
        crear_primer_administrador(UsuarioRepositorio(conexion))
    except SystemExit as error:
        conexion.close()
        raiz = tk.Tk()
        raiz.withdraw()
        messagebox.showerror("Viajes Aventura", str(error))
        raiz.destroy()
        raise  # el programa termina con el mismo mensaje en la terminal
    aplicacion = Aplicacion(conexion)
    try:
        aplicacion.mainloop()
    finally:
        conexion.close()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nPrograma cerrado.")
