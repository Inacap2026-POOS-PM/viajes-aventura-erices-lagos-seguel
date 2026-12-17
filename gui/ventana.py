"""Ventana principal: inicio de sesión, menú lateral, buscador de acciones (Ctrl+K)
y navegación entre pantallas.

Seguridad:
- El login usa UsuarioRepositorio.autenticar (bcrypt) y muestra el mismo mensaje si el
  usuario no existe o si la clave está mala, igual que la consola.
- Después de 3 intentos fallidos el botón se bloquea 30 segundos.
- Las pantallas de administrador no aparecen para un agente, y además ir_a() lo revisa.
- Si nadie usa el programa por 10 minutos, la sesión se cierra sola.
"""
import sqlite3
import time
import tkinter as tk
import traceback
from collections import namedtuple
from tkinter import messagebox

from gui import estilo as E
from gui.componentes import Boton, Campo, avisar, configurar_ttk, activar_rueda, texto
from gui.vistas_admin import VistaCostos, VistaDestinos, VistaPaquetes, VistaUsuarios
from gui.vistas_agencia import (
    VistaCatalogo, VistaClientes, VistaInicio, VistaReservar, VistaReservas,
)
from infraestructura.cliente_repositorio import ClienteRepositorio
from infraestructura.costo_repositorio import CostoRepositorio
from infraestructura.destino_repositorio import DestinoRepositorio
from infraestructura.paquete_repositorio import PaqueteRepositorio
from infraestructura.reserva_repositorio import ReservaRepositorio
from infraestructura.usuario_repositorio import UsuarioRepositorio
from infraestructura.venta_repositorio import VentaRepositorio
from main import INTENTOS_MAXIMOS, MENSAJE_LOGIN_FALLIDO

SEGUNDOS_BLOQUEO = 30
MINUTOS_INACTIVIDAD = 10

Seccion = namedtuple("Seccion", "clave icono nombre solo_admin clase")
SECCIONES = [
    Seccion("inicio", "⌂", "Inicio", False, VistaInicio),
    Seccion("catalogo", "⛰", "Paquetes y destinos", False, VistaCatalogo),
    Seccion("reservar", "✈", "Nueva reserva", False, VistaReservar),
    Seccion("reservas", "☰", "Reservas y ventas", False, VistaReservas),
    Seccion("clientes", "☺", "Clientes", False, VistaClientes),
    Seccion("destinos", "⚑", "Destinos", True, VistaDestinos),
    Seccion("paquetes", "▦", "Paquetes", True, VistaPaquetes),
    Seccion("costos", "＄", "Costos asociados", True, VistaCostos),
    Seccion("usuarios", "⚿", "Usuarios", True, VistaUsuarios),
]
POR_CLAVE = {seccion.clave: seccion for seccion in SECCIONES}


class BotonMenu(tk.Frame):
    """Opción del menú lateral, con una barrita de color cuando está elegida."""

    def __init__(self, padre, icono, nombre, comando):
        super().__init__(padre, bg=E.PANEL)
        self.barra = tk.Frame(self, bg=E.PANEL, width=4)
        self.barra.pack(side="left", fill="y")
        self.boton = tk.Button(self, text=f"  {icono}    {nombre}", command=comando, anchor="w",
                               relief="flat", bd=0, highlightthickness=0, bg=E.PANEL,
                               fg=E.TEXTO_SUAVE, activebackground=E.PANEL_2,
                               activeforeground=E.TEXTO, cursor="hand2", font=E.letra(10),
                               padx=14, pady=7)
        self.boton.pack(side="left", fill="x", expand=True)
        self.elegido = False
        self.boton.bind("<Enter>", lambda _e: self.elegido or self.boton.config(bg=E.PANEL_2))
        self.boton.bind("<Leave>", lambda _e: self.elegido or self.boton.config(bg=E.PANEL))

    def marcar(self, elegido):
        self.elegido = elegido
        self.barra.config(bg=E.ACENTO if elegido else E.PANEL)
        self.boton.config(bg=E.PANEL_2 if elegido else E.PANEL,
                          fg=E.TEXTO if elegido else E.TEXTO_SUAVE,
                          font=E.letra(10, "bold" if elegido else "normal"))


def dibujar_portada(lienzo):
    """Dibujo de la pantalla de inicio: sol, montañas y una ruta de vuelo."""
    lienzo.delete("all")
    ancho, alto = lienzo.winfo_width(), lienzo.winfo_height()
    if ancho < 50 or alto < 50:
        return
    lienzo.create_oval(ancho * 0.52, alto * 0.50, ancho * 0.52 + 190, alto * 0.50 + 190,
                       fill=E.ACENTO, outline="")
    lienzo.create_polygon(0, alto * 0.74, ancho * 0.22, alto * 0.56, ancho * 0.40, alto * 0.68,
                          ancho * 0.66, alto * 0.50, ancho, alto * 0.66, ancho, alto, 0, alto,
                          fill=E.MONTANA_1, outline="")
    # nieve en la cumbre más alta
    lienzo.create_polygon(ancho * 0.66, alto * 0.50, ancho * 0.60, alto * 0.545,
                          ancho * 0.64, alto * 0.535, ancho * 0.67, alto * 0.55,
                          ancho * 0.71, alto * 0.525, fill="#F4F7FA", outline="")
    lienzo.create_polygon(0, alto * 0.86, ancho * 0.30, alto * 0.70, ancho * 0.52, alto * 0.84,
                          ancho * 0.80, alto * 0.72, ancho, alto * 0.82, ancho, alto, 0, alto,
                          fill=E.MONTANA_2, outline="")
    puntos = [(ancho * 0.10, alto * 0.47), (ancho * 0.34, alto * 0.36),
              (ancho * 0.60, alto * 0.42), (ancho * 0.84, alto * 0.30)]
    lienzo.create_line(*[c for punto in puntos for c in punto], smooth=True, dash=(2, 6),
                       fill=E.TEXTO_SUAVE, width=2)
    for x, y in puntos[:-1]:
        lienzo.create_oval(x - 5, y - 5, x + 5, y + 5, fill=E.PANEL, outline=E.ACENTO, width=2)
    lienzo.create_text(puntos[-1][0], puntos[-1][1], text="✈", fill=E.ACENTO,
                       font=E.letra(24))
    lienzo.create_text(48, 70, anchor="nw", text="Viajes\nAventura", fill=E.TEXTO,
                       font=E.letra(34, "bold"))
    lienzo.create_text(50, 200, anchor="nw", fill=E.TEXTO_SUAVE, font=E.letra(11),
                       text="Arma paquetes, reserva cupos y vende,\ntodo desde un solo lugar.")
    lienzo.create_text(50, alto - 34, anchor="w", fill=E.TEXTO, font=E.letra(9),
                       text="Contraseñas con hash bcrypt  ·  Consultas parametrizadas")


def crear_icono(raiz):
    """Ícono de la ventana (32x32): sol naranjo con una montaña nevada, como la portada."""
    icono = tk.PhotoImage(master=raiz, width=32, height=32)
    for y in range(32):
        fila = []
        for x in range(32):
            dentro = (x - 15.5) ** 2 + (y - 15.5) ** 2 <= 15.5 ** 2
            montana = y >= 9 + abs(x - 16) * 0.9 and y <= 27
            nieve = montana and y <= 13
            if not dentro:
                fila.append("#0E1A24")
            elif nieve:
                fila.append("#F4F7FA")
            elif montana:
                fila.append("#1F3A4F")
            else:
                fila.append("#FF8A3D")
        icono.put("{" + " ".join(fila) + "}", to=(0, y))
    return icono


class Aplicacion(tk.Tk):
    def __init__(self, conexion):
        super().__init__()
        self.title("Viajes Aventura — Agencia de viajes")
        self.configure(bg=E.FONDO)
        self.iconphoto(True, crear_icono(self))
        self.ajustar_escala()
        activar_rueda(self)

        self.conexion = conexion
        self.usuarios = UsuarioRepositorio(conexion)
        self.clientes = ClienteRepositorio(conexion)
        self.destinos = DestinoRepositorio(conexion)
        self.paquetes = PaqueteRepositorio(conexion)
        self.costos = CostoRepositorio(conexion)
        self.reservas = ReservaRepositorio(conexion)
        self.ventas = VentaRepositorio(conexion)

        self.usuario = None
        self.seccion_actual = "inicio"
        self.fallos = 0
        self.bloqueado_hasta = 0.0
        self.ultima_actividad = time.monotonic()
        self.paleta = None

        self.protocol("WM_DELETE_WINDOW", self.cerrar)
        for evento in ("<Any-KeyPress>", "<Motion>", "<Button>"):
            self.bind_all(evento, self._actividad, add="+")
        self.bind_all("<Control-k>", self.abrir_paleta)
        self.bind_all("<Control-K>", self.abrir_paleta)
        self.tarea_inactividad = self.after(30_000, self._revisar_inactividad)
        self.mostrar_login()

    def ajustar_escala(self):
        """Adapta el tamaño al zoom de Windows y a la pantalla (notebook, proyector)."""
        E.ESCALA = max(1.0, self.winfo_fpixels("1i") / 96)
        ancho_pantalla, alto_pantalla = self.winfo_screenwidth(), self.winfo_screenheight()
        ancho = min(E.px(1240), ancho_pantalla - 40)
        alto = min(E.px(780), alto_pantalla - 90)  # deja espacio para la barra de tareas
        self.geometry(f"{ancho}x{alto}")
        self.minsize(min(E.px(960), ancho), min(E.px(620), alto))
        if ancho < E.px(1240) or alto < E.px(780):
            try:
                self.state("zoomed")  # pantalla chica: se abre maximizada (Windows)
            except tk.TclError:
                pass
        configurar_ttk(self)

    # ---------- errores: nunca se muestra un error técnico al usuario ----------
    def report_callback_exception(self, tipo, valor, rastro):
        if isinstance(valor, ValueError):
            # Las reglas de negocio avisan con ValueError y un mensaje para el usuario.
            avisar(self, str(valor), "error")
            return
        if isinstance(valor, sqlite3.OperationalError) and "locked" in str(valor):
            avisar(self, "La base de datos está ocupada por otro programa (por ejemplo, la "
                         "consola guardando algo). Espera unos segundos e inténtalo de nuevo. "
                         "No se guardó nada.", "error", segundos=10)
            return
        traceback.print_exception(tipo, valor, rastro)  # queda en la terminal para revisar
        messagebox.showerror(
            "Algo salió mal",
            "La acción no se pudo completar. No quedó nada guardado a medias, porque cada "
            "operación en la base de datos es una transacción.", parent=self)

    def _limpiar(self):
        for hijo in self.winfo_children():
            hijo.destroy()
        self.paleta = None

    # ---------- inicio de sesión ----------
    def mostrar_login(self):
        self._limpiar()
        self.usuario = None
        raiz = tk.Frame(self, bg=E.FONDO)
        raiz.pack(fill="both", expand=True)
        arte = tk.Canvas(raiz, bg=E.PANEL, highlightthickness=0, width=E.px(500))
        arte.pack(side="left", fill="y")
        arte.bind("<Configure>", lambda _e: dibujar_portada(arte))

        lado = tk.Frame(raiz, bg=E.FONDO)
        lado.pack(side="left", fill="both", expand=True)
        Boton(lado, "☾  Tema oscuro" if E.tema_actual == "mapa" else "☀  Tema claro",
              self.cambiar_tema, "fantasma").place(relx=1.0, x=-20, y=16, anchor="ne")
        caja = tk.Frame(lado, bg=E.FONDO)
        caja.place(relx=0.5, rely=0.5, anchor="center")
        texto(caja, "Hola de nuevo", 24, "bold").pack(anchor="w")
        texto(caja, "Ingresa con tu usuario de la agencia.", 11, color=E.TEXTO_SUAVE).pack(
            anchor="w", pady=(0, 22))
        self.campo_usuario = Campo(caja, "Usuario", largo_maximo=100, marcar_valido=False,
                                   ancho=32)
        self.campo_usuario.pack(fill="x", pady=(0, 6))
        self.campo_clave = Campo(caja, "Contraseña", oculto=True, largo_maximo=100,
                                 marcar_valido=False, ancho=32)
        self.campo_clave.pack(fill="x")
        self.error_login = texto(caja, "", 10, color=E.ERROR, wraplength=360)
        self.error_login.pack(anchor="w", pady=(8, 8))
        self.boton_entrar = Boton(caja, "Entrar", self.entrar, tamano=11)
        self.boton_entrar.pack(fill="x")
        texto(caja, "Tras 3 intentos fallidos se bloquea el ingreso por 30 segundos.", 9,
              color=E.TEXTO_SUAVE).pack(anchor="w", pady=(12, 0))
        for campo in (self.campo_usuario, self.campo_clave):
            campo.entrada.bind("<Return>", lambda _e: self.entrar())
        self.campo_usuario.foco()
        if self.bloqueado_hasta > time.monotonic():
            self._cuenta_regresiva()

    def entrar(self):
        if self.bloqueado_hasta > time.monotonic():
            return
        nombre = self.campo_usuario.var.get()
        clave = self.campo_clave.var.get()
        if not nombre.strip() or not clave:
            self.error_login.config(text="Escribe tu usuario y tu contraseña.")
            (self.campo_usuario if not nombre.strip() else self.campo_clave).foco()
            return
        usuario = self.usuarios.autenticar(nombre, clave)
        if usuario is not None:
            self.fallos = 0
            self.usuario = usuario
            self.mostrar_principal("inicio")
            avisar(self, f"Sesión iniciada: {usuario.describir()}.")
            return
        # Mismo mensaje si el usuario no existe o si la clave está mala.
        self.fallos += 1
        self.campo_clave.limpiar()
        self.campo_clave.foco()
        if self.fallos >= INTENTOS_MAXIMOS:
            self.fallos = 0
            self.bloqueado_hasta = time.monotonic() + SEGUNDOS_BLOQUEO
            self._cuenta_regresiva()
        else:
            quedan = INTENTOS_MAXIMOS - self.fallos
            self.error_login.config(text=f"{MENSAJE_LOGIN_FALLIDO} Te queda(n) {quedan} "
                                         "intento(s).")

    def _cuenta_regresiva(self):
        if self.usuario is not None or not self.boton_entrar.winfo_exists():
            return
        faltan = int(self.bloqueado_hasta - time.monotonic()) + 1
        if faltan > 0 and self.bloqueado_hasta > time.monotonic():
            self.boton_entrar.activar(False)
            self.error_login.config(text=f"Demasiados intentos fallidos. Espera {faltan} "
                                         "segundo(s) para intentarlo de nuevo.")
            self.after(1000, self._cuenta_regresiva)
        else:
            self.boton_entrar.activar(True)
            self.error_login.config(text="Ya puedes intentarlo de nuevo.")

    # ---------- ventana con menú ----------
    def mostrar_principal(self, seccion="inicio"):
        self._limpiar()
        self.ultima_actividad = time.monotonic()
        marco = tk.Frame(self, bg=E.FONDO)
        marco.pack(fill="both", expand=True)

        lateral = tk.Frame(marco, bg=E.PANEL, width=E.px(250))
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)
        logo = tk.Frame(lateral, bg=E.PANEL)
        logo.pack(fill="x", padx=20, pady=(20, 14))
        texto(logo, "✈", 22, color=E.ACENTO).pack(side="left", padx=(0, 10))
        titulos = tk.Frame(logo, bg=E.PANEL)
        titulos.pack(side="left")
        texto(titulos, "Viajes Aventura", 14, "bold").pack(anchor="w")
        texto(titulos, "Agencia de viajes", 9, color=E.TEXTO_SUAVE).pack(anchor="w")

        admin = self.usuario.es_administrador()
        # La tarjeta de sesión se ubica ANTES que el menú: así "Cerrar sesión" siempre se ve,
        # aunque la pantalla sea baja.
        sesion = tk.Frame(lateral, bg=E.PANEL_2, padx=14, pady=12)
        sesion.pack(side="bottom", fill="x", padx=12, pady=12)
        texto(sesion, f"● {self.usuario.nombre_usuario}", 11, "bold", color=E.EXITO).pack(
            anchor="w")
        texto(sesion, "Administrador" if admin else "Agente de ventas", 9,
              color=E.TEXTO_SUAVE).pack(anchor="w")
        botones = tk.Frame(sesion, bg=E.PANEL_2)
        botones.pack(fill="x", pady=(8, 4))
        Boton(botones, "Cerrar sesión", self.cerrar_sesion, "suave").pack(
            side="left", fill="x", expand=True)
        tema = Boton(botones, "☾" if E.tema_actual == "mapa" else "☀", self.cambiar_tema,
                     "suave", width=2)
        tema.pack(side="right", padx=(6, 0))
        texto(sesion, "Ctrl+K: buscar una acción", 8, color=E.TEXTO_SUAVE).pack(anchor="w")

        self.botones_menu = {}
        separado = False
        for seccion_menu in SECCIONES:
            if seccion_menu.solo_admin and not admin:
                continue
            if seccion_menu.solo_admin and not separado:
                texto(lateral, "ADMINISTRACIÓN", 8, "bold", color=E.TEXTO_SUAVE).pack(
                    anchor="w", padx=24, pady=(16, 4))
                separado = True
            boton = BotonMenu(lateral, seccion_menu.icono, seccion_menu.nombre,
                              lambda c=seccion_menu.clave: self.ir_a(c))
            boton.pack(fill="x")
            self.botones_menu[seccion_menu.clave] = boton


        self.contenido = tk.Frame(marco, bg=E.FONDO, padx=30, pady=24)
        self.contenido.pack(side="left", fill="both", expand=True)
        self.ir_a(seccion)

    def ir_a(self, clave, **datos):
        seccion = POR_CLAVE[clave]
        if seccion.solo_admin and not self.usuario.es_administrador():
            avisar(self, "Esa sección es solo para administradores.", "error")
            return
        anteriores = self.contenido.winfo_children()
        try:
            # Primero se arma la pantalla nueva. Si falla (por ejemplo, la base está
            # ocupada), se queda la anterior en vez de una pantalla en blanco.
            nueva = seccion.clase(self.contenido, self, **datos)
        except Exception:
            for hijo in self.contenido.winfo_children():
                if hijo not in anteriores:
                    hijo.destroy()
            raise
        for hijo in anteriores:
            hijo.destroy()
        for clave_menu, boton in self.botones_menu.items():
            boton.marcar(clave_menu == clave)
        self.seccion_actual = clave
        nueva.pack(fill="both", expand=True)

    # ---------- buscador de acciones (Ctrl+K) ----------
    def abrir_paleta(self, _evento=None):
        if self.usuario is None or self.grab_current() is not None:
            return  # sin sesión, o con una ventana modal abierta (venta, calendario...)
        if self.paleta is not None and self.paleta.winfo_exists():
            self.paleta.destroy()
            self.paleta = None
            return
        admin = self.usuario.es_administrador()
        acciones = [(f"{s.icono}  {s.nombre}", lambda c=s.clave: self.ir_a(c))
                    for s in SECCIONES if admin or not s.solo_admin]
        acciones += [("◐  Cambiar tema (claro / oscuro)", self.cambiar_tema),
                     ("⎋  Cerrar sesión", self.cerrar_sesion)]

        panel = tk.Frame(self, bg=E.PANEL, highlightthickness=2, highlightbackground=E.ACENTO,
                         padx=14, pady=12)
        panel.place(relx=0.5, rely=0.16, anchor="n", width=E.px(540))
        panel.lift()
        self.paleta = panel
        texto(panel, "¿Qué quieres hacer?  (Esc para cerrar)", 9, "bold",
              color=E.TEXTO_SUAVE).pack(anchor="w")
        busqueda = tk.StringVar()
        entrada = tk.Entry(panel, textvariable=busqueda, bg=E.PANEL_2, fg=E.TEXTO,
                           insertbackground=E.TEXTO, relief="flat", font=E.letra(13))
        entrada.pack(fill="x", ipady=8, pady=(6, 8))
        lista = tk.Frame(panel, bg=E.PANEL)
        lista.pack(fill="x")
        estado = {"indice": 0, "visibles": []}

        def ejecutar(funcion):
            panel.destroy()
            self.paleta = None
            funcion()

        def pintar(*_):
            for hijo in lista.winfo_children():
                hijo.destroy()
            buscado = E.sin_tildes(busqueda.get().strip())
            estado["visibles"] = [a for a in acciones if buscado in E.sin_tildes(a[0])]
            estado["indice"] = min(estado["indice"], max(len(estado["visibles"]) - 1, 0))
            if not estado["visibles"]:
                texto(lista, "Ninguna acción coincide.", 10, color=E.TEXTO_SUAVE).pack(
                    anchor="w", pady=6)
            for indice, (nombre, funcion) in enumerate(estado["visibles"]):
                elegido = indice == estado["indice"]
                fila = tk.Label(lista, text=nombre, anchor="w", padx=10, pady=6,
                                font=E.letra(10, "bold" if elegido else "normal"),
                                bg=E.ACENTO if elegido else E.PANEL,
                                fg=E.TEXTO_SOBRE_ACENTO if elegido else E.TEXTO, cursor="hand2")
                fila.pack(fill="x")
                fila.bind("<Button-1>", lambda _e, f=funcion: ejecutar(f))

        def mover(paso):
            if estado["visibles"]:
                estado["indice"] = (estado["indice"] + paso) % len(estado["visibles"])
                pintar()

        def aceptar(_evento=None):
            if estado["visibles"]:
                ejecutar(estado["visibles"][estado["indice"]][1])

        def cerrar(_evento=None):
            panel.destroy()
            self.paleta = None

        busqueda.trace_add("write", lambda *_: (estado.update(indice=0), pintar()))
        entrada.bind("<Down>", lambda _e: mover(1))
        entrada.bind("<Up>", lambda _e: mover(-1))
        entrada.bind("<Return>", aceptar)
        entrada.bind("<Escape>", cerrar)
        pintar()
        entrada.focus_set()

    # ---------- tema, sesión y cierre ----------
    def cambiar_tema(self):
        E.usar_tema("mapa" if E.tema_actual == "noche" else "noche")
        configurar_ttk(self)
        self.configure(bg=E.FONDO)
        if self.usuario is not None:
            self.mostrar_principal(self.seccion_actual)
        else:
            self.mostrar_login()

    def cerrar_sesion(self, por_inactividad=False):
        for hijo in self.winfo_children():
            if isinstance(hijo, tk.Toplevel):
                hijo.destroy()  # cierra diálogos abiertos (venta, calendario...)
        self.usuario = None
        self.mostrar_login()
        if por_inactividad:
            avisar(self, f"Se cerró la sesión por {MINUTOS_INACTIVIDAD} minutos sin uso.",
                   "info", segundos=15)
        else:
            avisar(self, "Sesión cerrada.", "info")

    def _actividad(self, _evento=None):
        self.ultima_actividad = time.monotonic()

    def _revisar_inactividad(self):
        sin_uso = time.monotonic() - self.ultima_actividad
        if self.usuario is not None and sin_uso > MINUTOS_INACTIVIDAD * 60:
            self.cerrar_sesion(por_inactividad=True)
        self.tarea_inactividad = self.after(30_000, self._revisar_inactividad)

    def destroy(self):
        self.after_cancel(self.tarea_inactividad)  # que no quede un reloj andando
        super().destroy()

    def cerrar(self):
        self.conexion.close()
        self.destroy()
