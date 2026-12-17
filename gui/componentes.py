"""Piezas reutilizables de la interfaz: botones, campos que se validan solos,
calendario, listas con scroll, avisos, diálogos y el pase de reserva.

Idea central: el usuario se equivoca, así que la interfaz no lo deja escribir datos
imposibles (letras en un precio, fechas inventadas) y le explica qué falta en vez
de mostrar un error técnico. Las reglas de negocio NO se repiten aquí: se usan las
mismas funciones de validación de dominio/ que usa la consola.
"""
import calendar
import tkinter as tk
from datetime import date
from tkinter import ttk

from dominio.validaciones import NUMERO_MAXIMO
from gui import estilo as E


# ---------- Estilos de ttk (tablas, listas desplegables y barras de scroll) ----------

def configurar_ttk(raiz):
    estilo = ttk.Style(raiz)
    estilo.theme_use("clam")
    estilo.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])  # sin borde
    estilo.configure("Treeview", background=E.PANEL, fieldbackground=E.PANEL,
                     foreground=E.TEXTO, rowheight=E.px(34), borderwidth=0, font=E.letra(10))
    estilo.map("Treeview", background=[("selected", E.ACENTO)],
               foreground=[("selected", E.TEXTO_SOBRE_ACENTO)])
    estilo.configure("Treeview.Heading", background=E.PANEL_2, foreground=E.TEXTO_SUAVE,
                     relief="flat", borderwidth=0, font=E.letra(9, "bold"), padding=(8, 7))
    estilo.map("Treeview.Heading", background=[("active", E.BORDE)])
    estilo.configure("Vertical.TScrollbar", background=E.PANEL_2, troughcolor=E.PANEL,
                     bordercolor=E.PANEL, arrowcolor=E.TEXTO_SUAVE, lightcolor=E.PANEL_2,
                     darkcolor=E.PANEL_2, gripcount=0)
    estilo.map("Vertical.TScrollbar", background=[("active", E.BORDE)])
    estilo.configure("TCombobox", fieldbackground=E.PANEL_2, background=E.PANEL_2,
                     foreground=E.TEXTO, arrowcolor=E.TEXTO, bordercolor=E.BORDE,
                     lightcolor=E.PANEL_2, darkcolor=E.PANEL_2, padding=7)
    estilo.map("TCombobox",
               fieldbackground=[("readonly", E.PANEL_2)], foreground=[("readonly", E.TEXTO)],
               selectbackground=[("readonly", E.PANEL_2)],
               selectforeground=[("readonly", E.TEXTO)])
    raiz.option_add("*TCombobox*Listbox.background", E.PANEL_2)
    raiz.option_add("*TCombobox*Listbox.foreground", E.TEXTO)
    raiz.option_add("*TCombobox*Listbox.selectBackground", E.ACENTO)
    raiz.option_add("*TCombobox*Listbox.selectForeground", E.TEXTO_SOBRE_ACENTO)
    raiz.option_add("*TCombobox*Listbox.font", E.letra(10))


# ---------- Textos y contenedores ----------

AL_CAMBIAR_TAMANO = "<Configure>"


def texto(padre, contenido, tamano=10, grosor="normal", color=None, **opciones):
    """Etiqueta que toma el fondo de su padre."""
    return tk.Label(padre, text=contenido, font=E.letra(tamano, grosor),
                    fg=color or E.TEXTO, bg=padre["bg"], justify="left", **opciones)


def ajustar_al_ancho(etiqueta):
    """Corta el texto en líneas según el ancho que tenga realmente la etiqueta."""
    etiqueta.bind(AL_CAMBIAR_TAMANO,
                  lambda e: etiqueta.config(wraplength=max(e.width - 4, 80)), add="+")


class Tarjeta(tk.Frame):
    def __init__(self, padre, relleno=18, **opciones):
        super().__init__(padre, bg=E.PANEL, highlightthickness=1, highlightbackground=E.BORDE,
                         highlightcolor=E.BORDE, padx=relleno, pady=relleno, **opciones)


def encabezado(padre, titulo, subtitulo=""):
    """Título grande de cada pantalla. Devuelve el marco por si se quieren agregar botones."""
    marco = tk.Frame(padre, bg=padre["bg"])
    marco.pack(fill="x")
    texto(marco, titulo, 20, "bold").pack(anchor="w")
    if subtitulo:
        texto(marco, subtitulo, 10, color=E.TEXTO_SUAVE).pack(anchor="w", pady=(2, 0))
    return marco


def titulo_paso(padre, titulo, subtitulo=""):
    texto(padre, titulo, 14, "bold").pack(anchor="w")
    if subtitulo:
        etiqueta = texto(padre, subtitulo, 10, color=E.TEXTO_SUAVE, anchor="w")
        etiqueta.pack(fill="x", pady=(2, 12))
        ajustar_al_ancho(etiqueta)


def vacio(padre, mensaje, boton=None):
    """Pantalla vacía que explica qué hacer, en vez de una lista en blanco."""
    marco = tk.Frame(padre, bg=padre["bg"])
    marco.pack(fill="both", expand=True, pady=30)
    texto(marco, "◌", 30, color=E.BORDE).pack()
    texto(marco, mensaje, 11, color=E.TEXTO_SUAVE, wraplength=420,
          justify="center").pack(pady=(4, 10))
    if boton:
        Boton(marco, *boton).pack()
    return marco


# Dibujar miles de tarjetas congela la ventana: se muestran pocas y se usa el buscador.
MAXIMO_TARJETAS = 30


def aviso_limite(padre, total):
    if total > MAXIMO_TARJETAS:
        texto(padre, f"Se muestran {MAXIMO_TARJETAS} de {total}. Escribe en «Buscar» para "
              "encontrar el resto.", 9, color=E.TEXTO_SUAVE).pack(anchor="w", pady=(4, 8))


def chip(padre, contenido, color):
    return tk.Label(padre, text=contenido, fg=color, bg=E.PANEL_2,
                    font=E.letra(9, "bold"), padx=9, pady=3)


def chip_cupos(padre, paquete):
    """Etiqueta de color según los cupos: verde, amarillo (últimos) o rojo (agotado)."""
    if paquete.fecha_inicio < date.today().isoformat():
        return chip(padre, "Ya salió", E.TEXTO_SUAVE)
    if paquete.cupos == 0:
        return chip(padre, "● Sin cupos", E.ERROR)
    if paquete.cupos == 1:
        return chip(padre, "● ¡Último cupo!", E.AVISO)
    if paquete.cupos <= 5:
        return chip(padre, f"● ¡Últimos {paquete.cupos} cupos!", E.AVISO)
    return chip(padre, f"● {paquete.cupos} cupos", E.EXITO)


def hacer_clickeable(widget, funcion):
    """Hace que un marco completo (con todo lo que tiene adentro) responda al clic."""
    widget.bind("<Button-1>", lambda _evento: funcion())
    widget.configure(cursor="hand2")
    for hijo in widget.winfo_children():
        hacer_clickeable(hijo, funcion)


# ---------- Botones ----------

class Boton(tk.Button):
    """Botón plano con color según su tipo: primario, secundario, peligro o fantasma."""

    def __init__(self, padre, contenido, comando, tipo="primario", tamano=10, **opciones):
        colores = {
            "primario": (E.ACENTO, E.ACENTO_HOVER, E.TEXTO_SOBRE_ACENTO),
            "secundario": (E.PANEL_2, E.BORDE, E.TEXTO),
            "suave": (E.BORDE, E.TEXTO_SUAVE, E.TEXTO),
            "peligro": (E.ERROR, E.ACENTO_HOVER, E.TEXTO_SOBRE_ACENTO),
            "fantasma": (padre["bg"], E.PANEL_2, E.TEXTO_SUAVE),
        }
        self._fondo, self._encima, letra_color = colores[tipo]
        super().__init__(padre, text=contenido, command=comando, bg=self._fondo,
                         fg=letra_color, activebackground=self._encima,
                         activeforeground=letra_color, disabledforeground=E.TEXTO_SUAVE,
                         relief="flat", bd=0, highlightthickness=0, cursor="hand2",
                         padx=16, pady=8, font=E.letra(tamano, "bold"), **opciones)
        self._activo = True
        self.bind("<Enter>", lambda _e: self._activo and self.config(bg=self._encima))
        self.bind("<Leave>", lambda _e: self._activo and self.config(bg=self._fondo))
        # Enter también presiona el botón cuando tiene el foco (además de la barra espaciadora).
        self.bind("<Return>", lambda _e: self.invoke())

    def activar(self, activo=True):
        self._activo = activo
        self.config(state="normal" if activo else "disabled",
                    bg=self._fondo if activo else E.PANEL_2,
                    cursor="hand2" if activo else "arrow")


class Segmentado(tk.Frame):
    """Grupo de botones donde solo uno queda elegido (como un interruptor)."""

    def __init__(self, padre, opciones, al_elegir=None, inicial=None):
        super().__init__(padre, bg=E.PANEL_2, padx=3, pady=3)
        self.valor = inicial
        self.al_elegir = al_elegir
        self.botones = {}
        for clave, nombre in opciones:
            boton = tk.Button(self, text=nombre, relief="flat", bd=0, highlightthickness=0,
                              cursor="hand2", padx=12, pady=5, font=E.letra(9, "bold"),
                              command=lambda c=clave: self.elegir(c))
            boton.pack(side="left", padx=1)
            self.botones[clave] = boton
        self._pintar()

    def elegir(self, clave):
        self.valor = clave
        self._pintar()
        if self.al_elegir:
            self.al_elegir(clave)

    def _pintar(self):
        for clave, boton in self.botones.items():
            elegido = clave == self.valor
            boton.config(bg=E.ACENTO if elegido else E.PANEL_2,
                         fg=E.TEXTO_SOBRE_ACENTO if elegido else E.TEXTO_SUAVE,
                         activebackground=E.ACENTO_HOVER if elegido else E.BORDE)


# ---------- Campos de texto que se validan mientras se escribe ----------

class Campo(tk.Frame):
    """Etiqueta + caja de texto + mensaje de ayuda o de error.

    validar(texto) es la misma función de validación del dominio: devuelve el valor
    limpio o lanza ValueError con un mensaje para el usuario.
    El ✓ verde aparece apenas el dato está bien; el error rojo aparece recién cuando
    el usuario sale del campo o intenta guardar (no se le grita mientras escribe).
    """

    def __init__(self, padre, etiqueta, validar=None, ayuda="", oculto=False,
                 solo_numeros=False, largo_maximo=100, opcional=False, al_cambiar=None,
                 valor="", mostrar_valido=None, marcar_valido=True, ancho=24):
        super().__init__(padre, bg=padre["bg"])
        self.validar = validar
        self.ayuda = ayuda
        self.opcional = opcional
        self.al_cambiar = al_cambiar
        self.mostrar_valido = mostrar_valido
        self.marcar_valido = marcar_valido
        self.mostrar_errores = False
        self.enfocado = False

        texto(self, etiqueta, 9, "bold", color=E.TEXTO_SUAVE).pack(anchor="w")
        self.borde = tk.Frame(self, bg=E.BORDE, padx=1, pady=1)
        self.borde.pack(fill="x", pady=(4, 2))
        caja = tk.Frame(self.borde, bg=E.PANEL_2)
        caja.pack(fill="x")

        # El teclado no deja escribir más del largo máximo ni letras en un número.
        def permitido(nuevo):
            # isascii(): solo 0-9. Sin esto pasarían "²", "١٢٣" o "１２３", que isdigit() acepta.
            es_numero = nuevo == "" or (nuevo.isascii() and nuevo.isdigit())
            return len(nuevo) <= largo_maximo and (not solo_numeros or es_numero)

        self.var = tk.StringVar(value=valor)
        self.entrada = tk.Entry(caja, textvariable=self.var, show="•" if oculto else "",
                                bg=E.PANEL_2, fg=E.TEXTO, insertbackground=E.TEXTO,
                                relief="flat", font=E.letra(11), width=ancho,
                                validate="key",
                                validatecommand=(self.register(permitido), "%P"))
        self.entrada.pack(side="left", fill="x", expand=True, ipady=7, padx=(10, 4))
        self.icono = tk.Label(caja, text="", bg=E.PANEL_2, font=E.letra(11, "bold"), width=2)
        self.icono.pack(side="right", padx=(0, 4))
        if oculto:
            self._ver = tk.Button(caja, text="Ver", command=self._alternar_ver, relief="flat",
                                  bd=0, bg=E.PANEL_2, fg=E.TEXTO_SUAVE, cursor="hand2",
                                  activebackground=E.PANEL_2, font=E.letra(8, "bold"))
            self._ver.pack(side="right")
            self.entrada.bind("<KeyRelease>", self._revisar_mayusculas, add="+")
        self.mensaje = tk.Label(self, text=ayuda, fg=E.TEXTO_SUAVE, bg=self["bg"],
                                font=E.letra(9), anchor="w", justify="left")
        self.mensaje.pack(anchor="w", fill="x")
        ajustar_al_ancho(self.mensaje)

        self.var.trace_add("write", self._cambio)
        self.entrada.bind("<FocusIn>", self._entrar, add="+")
        self.entrada.bind("<FocusOut>", self._salir, add="+")
        if valor:
            self._pintar()

    # --- lectura del valor ---
    def resultado(self):
        """Devuelve (valor, error). Si hay error, valor es None."""
        contenido = self.var.get()
        if not contenido.strip():
            return ("", None) if self.opcional else (None, "Este dato es obligatorio.")
        if self.validar is None:
            return contenido.strip(), None
        try:
            return self.validar(contenido), None
        except ValueError as error:
            return None, str(error)

    @property
    def valido(self):
        return self.resultado()[1] is None

    def valor(self):
        return self.resultado()[0]

    # --- cambios ---
    def poner(self, contenido):
        self.var.set(contenido)

    def limpiar(self):
        self.mostrar_errores = False
        self.var.set("")
        self._pintar()

    def marcar_errores(self):
        self.mostrar_errores = True
        self._pintar()

    def foco(self):
        self.entrada.focus_set()
        self.entrada.icursor("end")

    def revisar(self):
        self._pintar()

    # --- eventos ---
    def _cambio(self, *_):
        self._pintar()
        if self.al_cambiar:
            self.al_cambiar()

    def _entrar(self, _evento):
        self.enfocado = True
        self._pintar()

    def _salir(self, _evento):
        self.enfocado = False
        if self.var.get().strip():
            self.mostrar_errores = True
        self._pintar()

    def _alternar_ver(self):
        visible = self.entrada.cget("show") == ""
        self.entrada.config(show="•" if visible else "")
        self._ver.config(text="Ver" if visible else "Ocultar")

    def _revisar_mayusculas(self, evento):
        # En Windows el bit 0x2 del estado indica que Bloq Mayús está activado.
        if evento.state & 0x2:
            self.mensaje.config(text="⚠ Bloq Mayús está activado.", fg=E.AVISO)
        else:
            self._pintar()

    def _pintar(self):
        valor, error = self.resultado()
        vacio_ = not self.var.get().strip()
        if error is None and not vacio_:
            icono, color_icono = ("✓", E.EXITO) if self.marcar_valido else ("", E.TEXTO)
            extra = self.mostrar_valido(valor) if self.mostrar_valido else self.ayuda
            mensaje, color_mensaje, color_borde = extra, E.TEXTO_SUAVE, None
        elif error and self.mostrar_errores:
            icono, color_icono = "✕", E.ERROR
            mensaje, color_mensaje, color_borde = error, E.ERROR, E.ERROR
        else:
            icono, color_icono = "", E.TEXTO
            mensaje, color_mensaje, color_borde = self.ayuda, E.TEXTO_SUAVE, None
        self.icono.config(text=icono, fg=color_icono)
        self.mensaje.config(text=mensaje, fg=color_mensaje)
        self.borde.config(bg=color_borde or (E.ACENTO if self.enfocado else E.BORDE))


def validar_numero(minimo=0, maximo=NUMERO_MAXIMO):
    """Crea una función de validación para números enteros entre minimo y maximo."""
    def validar(contenido):
        numero = int(contenido)  # el campo ya solo acepta dígitos
        if not minimo <= numero <= maximo:
            raise ValueError(f"Debe ser un número entre {minimo} y {maximo:,}.".replace(",", "."))
        return numero
    return validar


def revisar_campos(raiz, campos):
    """Antes de guardar: marca en rojo lo que falta y avisa. Devuelve True si todo está bien."""
    malos = [campo for campo in campos if not campo.valido]
    for campo in malos:
        campo.marcar_errores()
    if malos:
        avisar(raiz, "Revisa los datos marcados en rojo.", "error")
        if hasattr(malos[0], "foco"):
            malos[0].foco()
    return not malos


# ---------- Fechas: se eligen en un calendario, no se escriben ----------

class CampoFecha(tk.Frame):
    """desde() devuelve la fecha mínima permitida (AAAA-MM-DD), o None si todavía
    no se puede elegir (por ejemplo, el término antes de elegir el inicio)."""

    def __init__(self, padre, etiqueta, desde, valor=None, al_cambiar=None,
                 aviso_sin_minimo="Primero elige la fecha de inicio."):
        super().__init__(padre, bg=padre["bg"])
        self.desde = desde
        self.valor_iso = valor
        self.al_cambiar = al_cambiar
        self.aviso_sin_minimo = aviso_sin_minimo
        self.mostrar_errores = False
        texto(self, etiqueta, 9, "bold", color=E.TEXTO_SUAVE).pack(anchor="w")
        self.borde = tk.Frame(self, bg=E.BORDE, padx=1, pady=1)
        self.borde.pack(fill="x", pady=(4, 2))
        self.boton = tk.Button(self.borde, command=self.abrir, anchor="w", relief="flat", bd=0,
                               bg=E.PANEL_2, fg=E.TEXTO, activebackground=E.BORDE,
                               activeforeground=E.TEXTO, cursor="hand2", font=E.letra(11),
                               padx=10, pady=7)
        self.boton.pack(fill="x")
        self.mensaje = texto(self, "", 9, color=E.TEXTO_SUAVE, wraplength=200)
        self.mensaje.pack(anchor="w")
        self.revisar()

    def abrir(self):
        minimo = self.desde()
        if minimo is None:
            self.mensaje.config(text=self.aviso_sin_minimo, fg=E.AVISO)
            return
        inicial = self.valor_iso if self.valor_iso and self.valor_iso >= minimo else minimo
        Calendario(self, minimo, inicial, self._elegida)

    def _elegida(self, iso):
        self.valor_iso = iso
        self.mostrar_errores = True
        self.revisar()
        if self.al_cambiar:
            self.al_cambiar()

    def error(self):
        minimo = self.desde()
        if self.valor_iso is None:
            return "Elige una fecha."
        if minimo is not None and self.valor_iso < minimo:
            return f"No puede ser anterior al {E.fecha_corta(minimo)}."
        return None

    @property
    def valido(self):
        return self.error() is None

    def marcar_errores(self):
        self.mostrar_errores = True
        self.revisar()

    def revisar(self):
        if self.valor_iso:
            self.boton.config(text=f"▦  {E.fecha_corta(self.valor_iso)}", fg=E.TEXTO)
        else:
            self.boton.config(text="▦  Elegir fecha", fg=E.TEXTO_SUAVE)
        error = self.error()
        if error and self.mostrar_errores:
            self.mensaje.config(text=error, fg=E.ERROR)
            self.borde.config(bg=E.ERROR)
        else:
            self.mensaje.config(text="", fg=E.TEXTO_SUAVE)
            self.borde.config(bg=E.BORDE)


class Calendario(tk.Toplevel):
    """Ventanita con un mes. Los días anteriores al mínimo no se pueden elegir."""

    def __init__(self, campo, minimo, inicial, al_elegir):
        super().__init__(campo)
        self.withdraw()
        self.title("Elegir fecha")
        self.configure(bg=E.PANEL, padx=14, pady=12)
        self.resizable(False, False)
        self.transient(campo.winfo_toplevel())
        self.minimo = date.fromisoformat(minimo)
        self.elegida = inicial
        self.al_elegir = al_elegir
        inicio = date.fromisoformat(inicial)
        self.anio, self.mes = inicio.year, inicio.month

        cabecera = tk.Frame(self, bg=E.PANEL)
        cabecera.pack(fill="x", pady=(0, 8))
        self.boton_antes = Boton(cabecera, "◀", lambda: self._mover(-1), "secundario")
        self.boton_antes.pack(side="left")
        Boton(cabecera, "▶", lambda: self._mover(1), "secundario").pack(side="right")
        self.titulo = texto(cabecera, "", 11, "bold")
        self.titulo.pack(side="left", expand=True)
        self.grilla = tk.Frame(self, bg=E.PANEL)
        self.grilla.pack()
        self._dibujar()

        self.update_idletasks()
        x = campo.winfo_rootx()
        y = campo.winfo_rooty() + campo.winfo_height()
        self.geometry(f"+{x}+{y}")
        self.deiconify()
        tomar_foco_exclusivo(self)
        self.focus_set()
        self.bind("<Escape>", lambda _e: self.destroy())

    def _mover(self, meses):
        total = self.anio * 12 + (self.mes - 1) + meses
        anio, mes = divmod(total, 12)
        if not 1 <= anio <= 9999:
            return  # Python no maneja fechas fuera de los años 1 a 9999
        self.anio, self.mes = anio, mes + 1
        self._dibujar()

    def _dibujar(self):
        for hijo in self.grilla.winfo_children():
            hijo.destroy()
        self.titulo.config(text=f"{E.MESES[self.mes - 1].capitalize()} {self.anio}")
        self.boton_antes.activar((self.anio, self.mes) > (self.minimo.year, self.minimo.month))
        for columna, nombre in enumerate(["Lu", "Ma", "Mi", "Ju", "Vi", "Sá", "Do"]):
            texto(self.grilla, nombre, 9, "bold", color=E.TEXTO_SUAVE).grid(
                row=0, column=columna, pady=(0, 4))
        semanas = calendar.Calendar().monthdayscalendar(self.anio, self.mes)
        for fila, semana in enumerate(semanas, start=1):
            for columna, dia in enumerate(semana):
                if dia != 0:  # 0 = día de otro mes
                    self._boton_dia(date(self.anio, self.mes, dia)).grid(
                        row=fila, column=columna, padx=2, pady=2, ipady=3)

    def _boton_dia(self, fecha):
        permitido = fecha >= self.minimo
        elegido = fecha.isoformat() == self.elegida
        return tk.Button(
            self.grilla, text=str(fecha.day), width=3, relief="flat", bd=0,
            bg=E.ACENTO if elegido else E.PANEL_2,
            fg=E.TEXTO_SOBRE_ACENTO if elegido else E.TEXTO,
            activebackground=E.ACENTO_HOVER, disabledforeground=E.BORDE,
            font=E.letra(10, "bold" if fecha == date.today() else "normal"),
            cursor="hand2" if permitido else "arrow",
            state="normal" if permitido else "disabled",
            command=lambda: self._elegir(fecha),
        )

    def _elegir(self, fecha):
        self.destroy()
        self.al_elegir(fecha.isoformat())


# ---------- Listas con scroll y tablas ----------

class ListaDesplazable(tk.Frame):
    """Marco con barra de scroll. Los elementos se agregan dentro de .interior."""

    def __init__(self, padre, alto=200):
        super().__init__(padre, bg=padre["bg"])
        self.lienzo = tk.Canvas(self, bg=self["bg"], highlightthickness=0, bd=0,
                                height=E.px(alto))
        barra = ttk.Scrollbar(self, orient="vertical", command=self.lienzo.yview)
        self.interior = tk.Frame(self.lienzo, bg=self["bg"])
        ventana = self.lienzo.create_window(0, 0, window=self.interior, anchor="nw")
        self.lienzo.configure(yscrollcommand=barra.set)
        self.lienzo.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        self.interior.bind(AL_CAMBIAR_TAMANO, lambda _e: self.lienzo.configure(
            scrollregion=self.lienzo.bbox("all")))
        self.lienzo.bind(AL_CAMBIAR_TAMANO,
                         lambda e: self.lienzo.itemconfigure(ventana, width=e.width))
        self.lienzo.desplazable = True  # lo usa activar_rueda

    def limpiar(self):
        for hijo in self.interior.winfo_children():
            hijo.destroy()
        self.lienzo.yview_moveto(0)


def _lista_bajo_el_puntero(raiz, evento):
    """Busca, desde el widget bajo el mouse hacia arriba, una ListaDesplazable."""
    try:
        widget = raiz.winfo_containing(evento.x_root, evento.y_root)
    except (KeyError, tk.TclError):
        return None
    while widget is not None:
        if isinstance(widget, (ttk.Treeview, tk.Listbox, tk.Text)):
            return None  # ya tienen su propio scroll
        # La primera lista que de verdad tenga algo que mover (si no, se sigue hacia afuera).
        if getattr(widget, "desplazable", False) and widget.yview() != (0.0, 1.0):
            return widget
        widget = widget.master
    return None


def activar_rueda(raiz):
    """La rueda del mouse mueve la lista que está bajo el puntero."""
    def girar(evento):
        lienzo = _lista_bajo_el_puntero(raiz, evento)
        if lienzo is not None:
            pasos = int(-evento.delta / 120) or (-1 if evento.delta > 0 else 1)
            lienzo.yview_scroll(pasos, "units")
    raiz.bind_all("<MouseWheel>", girar)


def crear_tabla(padre, columnas, alto=12):
    """columnas: lista de (clave, título, ancho, alineación). Devuelve la tabla."""
    marco = tk.Frame(padre, bg=E.PANEL, highlightthickness=1, highlightbackground=E.BORDE)
    marco.pack(fill="both", expand=True)
    tabla = ttk.Treeview(marco, columns=[c[0] for c in columnas], show="headings",
                         height=alto, selectmode="browse")
    for clave, titulo, ancho, alineacion in columnas:
        tabla.heading(clave, text=titulo, anchor=alineacion)
        tabla.column(clave, width=ancho, minwidth=40, anchor=alineacion, stretch=False)
    total = sum(columna[2] for columna in columnas)

    def repartir(evento):
        # Cada columna ocupa su parte del ancho real: en pantallas chicas no se esconden.
        for clave, _, ancho, _ in columnas:
            tabla.column(clave, width=max(int(evento.width * ancho / total), 40))
    tabla.bind(AL_CAMBIAR_TAMANO, repartir, add="+")
    barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
    tabla.configure(yscrollcommand=barra.set)
    tabla.pack(side="left", fill="both", expand=True)
    barra.pack(side="right", fill="y")
    return tabla


# ---------- Avisos y diálogos ----------

def avisar(raiz, mensaje, tipo="exito", accion=None, segundos=5):
    """Aviso flotante arriba a la derecha que se va solo.
    accion=(texto, función) agrega un botón, por ejemplo "Deshacer"."""
    anterior = getattr(raiz, "aviso_actual", None)
    if anterior is not None and anterior.winfo_exists():
        anterior.destroy()
    color = {"exito": E.EXITO, "error": E.ERROR, "info": E.INFO, "aviso": E.AVISO}[tipo]
    icono = {"exito": "✓", "error": "✕", "info": "i", "aviso": "!"}[tipo]
    marco = tk.Frame(raiz, bg=E.PANEL_2, highlightthickness=1, highlightbackground=color)
    tk.Frame(marco, bg=color, width=5).pack(side="left", fill="y")
    tk.Label(marco, text=icono, fg=color, bg=E.PANEL_2, font=E.letra(13, "bold")).pack(
        side="left", padx=(12, 8), pady=12)
    tk.Label(marco, text=mensaje, fg=E.TEXTO, bg=E.PANEL_2, font=E.letra(10),
             wraplength=E.px(380), justify="left").pack(side="left", padx=(0, 10))
    if accion:
        nombre, funcion = accion

        def hacer():
            marco.destroy()
            funcion()
        Boton(marco, nombre, hacer, "secundario").pack(side="left", padx=(0, 6), pady=8)
        segundos = max(segundos, 8)  # más tiempo para alcanzar a deshacer
    tk.Button(marco, text="✕", command=marco.destroy, relief="flat", bd=0, bg=E.PANEL_2,
              fg=E.TEXTO_SUAVE, activebackground=E.PANEL_2, cursor="hand2").pack(
        side="left", padx=(0, 10))
    marco.place(relx=1.0, y=18, anchor="ne", x=-24)
    marco.lift()
    raiz.aviso_actual = marco
    raiz.after(segundos * 1000, lambda: marco.winfo_exists() and marco.destroy())


def tomar_foco_exclusivo(ventana):
    """Hace la ventana modal (grab). Si otro programa tiene el foco exclusivo, Tk lanza
    un error; en ese caso la ventana igual se abre, solo que sin bloquear la principal."""
    try:
        ventana.grab_set()
    except tk.TclError:
        pass


def centrar(ventana, sobre):
    ventana.update_idletasks()
    ancho, alto = ventana.winfo_reqwidth(), ventana.winfo_reqheight()
    x = sobre.winfo_rootx() + (sobre.winfo_width() - ancho) // 2
    y = sobre.winfo_rooty() + (sobre.winfo_height() - alto) // 3
    ventana.geometry(f"+{max(x, 0)}+{max(y, 0)}")


class Dialogo(tk.Toplevel):
    """Ventana modal: mientras está abierta no se puede usar la ventana principal."""

    def __init__(self, raiz, titulo):
        super().__init__(raiz)
        self.withdraw()
        self.title(titulo)
        self.configure(bg=E.PANEL)
        self.resizable(False, False)
        self.transient(raiz)
        self.cuerpo = tk.Frame(self, bg=E.PANEL, padx=26, pady=22)
        self.cuerpo.pack(fill="both", expand=True)
        self.bind("<Escape>", lambda _e: self.destroy())

    def mostrar(self):
        centrar(self, self.master)
        self.deiconify()
        tomar_foco_exclusivo(self)
        self.focus_set()


def preguntar(raiz, titulo, mensaje, texto_si="Sí, continuar", peligro=False):
    """Pregunta sí/no. El botón que tiene el foco es "Cancelar": un Enter apurado no borra nada."""
    dialogo = Dialogo(raiz, titulo)
    respuesta = {"si": False}
    texto(dialogo.cuerpo, titulo, 14, "bold").pack(anchor="w")
    texto(dialogo.cuerpo, mensaje, 10, color=E.TEXTO_SUAVE, wraplength=400).pack(
        anchor="w", pady=(6, 18))
    botones = tk.Frame(dialogo.cuerpo, bg=E.PANEL)
    botones.pack(fill="x")

    def si():
        respuesta["si"] = True
        dialogo.destroy()
    Boton(botones, texto_si, si, "peligro" if peligro else "primario").pack(side="right")
    cancelar = Boton(botones, "Cancelar", dialogo.destroy, "secundario")
    cancelar.pack(side="right", padx=(0, 8))
    dialogo.mostrar()
    cancelar.focus_set()
    dialogo.wait_window()
    return respuesta["si"]


# ---------- Dibujos: ruta de pasos y pase de reserva ----------

class Ruta(tk.Canvas):
    """Muestra los pasos como una ruta de vuelo: el avión ✈ marca el paso actual."""

    def __init__(self, padre, pasos, al_tocar=None):
        super().__init__(padre, height=E.px(74), bg=padre["bg"], highlightthickness=0)
        self.pasos = pasos
        self.actual = 0
        self.al_tocar = al_tocar
        self.bind(AL_CAMBIAR_TAMANO, lambda _e: self.dibujar())
        self.bind("<Button-1>", self._clic)

    def mover(self, paso):
        self.actual = paso
        self.dibujar()

    def _x(self, indice):
        margen = 70
        ancho = max(self.winfo_width() / E.ESCALA - 2 * margen, 100)
        return margen + ancho * indice / (len(self.pasos) - 1)

    def dibujar(self):
        self.delete("all")
        y = 26
        ultimo = len(self.pasos) - 1
        self.create_line(self._x(0), y, self._x(ultimo), y, fill=E.BORDE, width=3, dash=(6, 5))
        self.create_line(self._x(0), y, self._x(min(self.actual, ultimo)), y,
                         fill=E.ACENTO, width=3)
        for indice, nombre in enumerate(self.pasos):
            x = self._x(indice)
            if indice == self.actual:
                self.create_oval(x - 17, y - 17, x + 17, y + 17, fill=E.ACENTO, outline="")
                self.create_text(x, y, text="✈", fill=E.TEXTO_SOBRE_ACENTO, font=E.letra(13))
            elif indice < self.actual:
                self.create_oval(x - 12, y - 12, x + 12, y + 12, fill=E.ACENTO, outline="")
                self.create_text(x, y, text="✓", fill=E.TEXTO_SOBRE_ACENTO,
                                 font=E.letra(10, "bold"))
            else:
                self.create_oval(x - 12, y - 12, x + 12, y + 12, fill=self["bg"],
                                 outline=E.BORDE, width=2)
                self.create_text(x, y, text=str(indice + 1), fill=E.TEXTO_SUAVE,
                                 font=E.letra(9, "bold"))
            self.create_text(x, y + 32, text=nombre,
                             fill=E.TEXTO if indice <= self.actual else E.TEXTO_SUAVE,
                             font=E.letra(10, "bold" if indice == self.actual else "normal"))
        self.scale("all", 0, 0, E.ESCALA, E.ESCALA)  # se adapta al zoom de Windows

    def _clic(self, evento):
        # Solo se puede volver a un paso ya hecho.
        for indice in range(min(self.actual, len(self.pasos))):
            if abs(evento.x / E.ESCALA - self._x(indice)) < 24 and self.al_tocar:
                self.al_tocar(indice)


def rectangulo_redondeado(lienzo, x1, y1, x2, y2, radio, **opciones):
    puntos = [x1 + radio, y1, x2 - radio, y1, x2, y1, x2, y1 + radio, x2, y2 - radio, x2, y2,
              x2 - radio, y2, x1 + radio, y2, x1, y2, x1, y2 - radio, x1, y1 + radio, x1, y1]
    return lienzo.create_polygon(puntos, smooth=True, **opciones)


class PaseReserva(tk.Canvas):
    """La reserva confirmada dibujada como un pase de abordar."""

    ANCHO, ALTO = 640, 236

    def __init__(self, padre, numero, cliente, paquete, inicio, termino, personas, total):
        super().__init__(padre, width=E.px(self.ANCHO), height=E.px(self.ALTO),
                         bg=padre["bg"], highlightthickness=0)
        ancho, alto, fondo = self.ANCHO, self.ALTO, padre["bg"]
        corte = ancho - 190
        rectangulo_redondeado(self, 3, 3, ancho - 3, alto - 3, 22, fill=E.PANEL_2,
                              outline=E.BORDE, width=2)
        # Muescas y línea punteada donde se "corta" el talón.
        for y in (0, alto):
            self.create_oval(corte - 15, y - 15, corte + 15, y + 15, fill=fondo, outline=fondo)
        self.create_line(corte, 20, corte, alto - 20, fill=E.BORDE, width=2, dash=(4, 5))

        self.create_text(30, 34, anchor="w", text="✈  VIAJES AVENTURA", fill=E.ACENTO,
                         font=E.letra(12, "bold"))
        self.create_text(30, 56, anchor="w", text="PASE DE RESERVA", fill=E.TEXTO_SUAVE,
                         font=E.letra(8, "bold"))

        def dato(x, y, titulo, valor, largo=30):
            self.create_text(x, y, anchor="w", text=titulo, fill=E.TEXTO_SUAVE,
                             font=E.letra(8, "bold"))
            self.create_text(x, y + 20, anchor="w", text=E.cortar(valor, largo), fill=E.TEXTO,
                             font=E.letra(11, "bold"))

        dato(30, 92, "PASAJERO", cliente, 26)
        dato(250, 92, "PAQUETE", paquete, 22)
        dato(30, 150, "SALIDA", E.fecha_corta(inicio))
        dato(150, 150, "REGRESO", E.fecha_corta(termino))
        dato(270, 150, "PERSONAS", str(personas))

        # "Código de barras" decorativo hecho con el número de reserva.
        x = 30
        for cifra in f"{numero:06d}{personas:02d}{total}"[:34]:
            grosor = 1 + int(cifra) % 3
            self.create_rectangle(x, 196, x + grosor, 218, fill=E.TEXTO_SUAVE, outline="")
            x += grosor + 3

        talon = corte + (ancho - corte) / 2
        self.create_text(talon, 46, text="N° DE RESERVA", fill=E.TEXTO_SUAVE,
                         font=E.letra(8, "bold"))
        self.create_text(talon, 82, text=f"{numero:04d}", fill=E.TEXTO,
                         font=(E.LETRA_TICKET, 28, "bold"))
        self.create_text(talon, 128, text="TOTAL", fill=E.TEXTO_SUAVE, font=E.letra(8, "bold"))
        self.create_text(talon, 150, text=E.pesos(total), fill=E.ACENTO,
                         font=E.letra(14, "bold"))
        self.create_rectangle(talon - 58, 180, talon + 58, 206, outline=E.EXITO, width=2)
        self.create_text(talon, 193, text="CONFIRMADA", fill=E.EXITO, font=E.letra(10, "bold"))
        # Se dibuja en tamaño base y se escala todo junto según el zoom de Windows.
        self.scale("all", 0, 0, E.ESCALA, E.ESCALA)
