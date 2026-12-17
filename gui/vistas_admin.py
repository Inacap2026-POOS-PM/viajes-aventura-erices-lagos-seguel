"""Pantallas solo para administradores: destinos, paquetes, costos asociados y usuarios.

Destinos, paquetes y costos se manejan igual (tabla a la izquierda, formulario a la
derecha), así que comparten la clase VistaCrud y cada una solo define lo propio.
"Eliminar" oculta (no borra): se puede deshacer al tiro o recuperar después.
"""
import tkinter as tk
from datetime import date
from tkinter import ttk

from dominio.paquete import PaqueteTuristico
from dominio.validaciones import LARGO_DESCRIPCION, validar_texto
from gui import estilo as E
from gui.componentes import (
    MAXIMO_TARJETAS, Boton, Campo, CampoFecha, ListaDesplazable, Segmentado, Tarjeta, avisar, crear_tabla,
    encabezado, preguntar, revisar_campos, texto, validar_numero,
)
from infraestructura.usuario_repositorio import (
    LARGO_MAXIMO_CLAVE_BYTES, LARGO_MAXIMO_USUARIO, LARGO_MINIMO_CLAVE, clave_muy_larga,
    problema_de_clave,
)


class VistaCrud(tk.Frame):
    """Base para crear, modificar, eliminar (ocultar) y recuperar."""

    titulo = ""
    subtitulo = ""
    singular = ""
    plural = ""
    columnas = []
    ancho_panel = 380

    def __init__(self, padre, app):
        super().__init__(padre, bg=E.FONDO)
        self.app = app
        self.activos = True
        self.seleccionado = None
        self.objetos = {}
        encabezado(self, self.titulo, self.subtitulo)
        self.zona_superior()

        cuerpo = tk.Frame(self, bg=E.FONDO)
        cuerpo.pack(fill="both", expand=True, pady=(14, 0))
        self.panel = Tarjeta(cuerpo, width=E.px(self.ancho_panel))
        self.panel.pack(side="right", fill="y", padx=(16, 0))
        self.panel.pack_propagate(False)
        izquierda = tk.Frame(cuerpo, bg=E.FONDO)
        izquierda.pack(side="left", fill="both", expand=True)
        barra = tk.Frame(izquierda, bg=E.FONDO)
        barra.pack(fill="x", pady=(0, 8))
        self.selector = Segmentado(barra, [("activos", "Activos"), ("eliminados", "Eliminados")],
                                   self._cambiar_vista, "activos")
        self.selector.pack(side="left")
        Boton(barra, f"＋  Nuevo {self.singular}", self.nuevo).pack(side="right")
        self.mensaje_vacio = texto(izquierda, "", 10, color=E.TEXTO_SUAVE)
        self.mensaje_vacio.pack(side="bottom", anchor="w", pady=(8, 0))
        self.tabla = crear_tabla(izquierda, self.columnas)
        self.tabla.bind("<<TreeviewSelect>>", lambda _e: self._seleccion())
        self.cargar()
        self.nuevo()

    # --- lo que define cada pantalla ---
    def zona_superior(self):
        """Espacio opcional entre el título y la tabla (lo usa Costos)."""

    @property
    def repositorio(self):
        raise NotImplementedError

    def listar(self, activos):
        raise NotImplementedError

    def fila(self, objeto):
        raise NotImplementedError

    def construir_formulario(self, zona, objeto):
        raise NotImplementedError

    def guardar_datos(self, objeto):
        """Crea o modifica. Devuelve el mensaje de éxito, o None si faltan datos."""
        raise NotImplementedError

    # --- comportamiento común ---
    def cargar(self):
        lista = self.listar(self.activos)
        self.objetos = {str(objeto.id): objeto for objeto in lista}
        self.tabla.delete(*self.tabla.get_children())
        for objeto in lista:
            self.tabla.insert("", "end", iid=str(objeto.id), values=self.fila(objeto))
        if lista:
            self.mensaje_vacio.config(text=f"{len(lista)} {self.plural}. Haz clic en uno "
                                           "para verlo o modificarlo.")
        elif self.activos:
            self.mensaje_vacio.config(text=f"Todavía no hay {self.plural}. Usa «Nuevo "
                                           f"{self.singular}» para crear el primero.")
        else:
            self.mensaje_vacio.config(text=f"No hay {self.plural} eliminados.")

    def _cambiar_vista(self, vista):
        self.activos = vista == "activos"
        self.cargar()
        if self.activos:
            self.nuevo()
        else:
            self._panel_recuperar(None)

    def _seleccion(self):
        seleccion = self.tabla.selection()
        objeto = self.objetos.get(seleccion[0]) if seleccion else None
        if not self.activos:
            self._panel_recuperar(objeto)
        elif objeto is not None:
            self._formulario(objeto)

    def nuevo(self):
        if not self.activos:
            self.selector.elegir("activos")
            return
        self.tabla.selection_remove(self.tabla.selection())
        self._formulario(None)

    def _limpiar_panel(self):
        for hijo in self.panel.winfo_children():
            hijo.destroy()

    def _formulario(self, objeto):
        self.seleccionado = objeto
        self._limpiar_panel()
        texto(self.panel, f"Modificar {self.singular}" if objeto else f"Nuevo {self.singular}",
              14, "bold").pack(anchor="w", pady=(0, 10))
        pie = tk.Frame(self.panel, bg=E.PANEL)
        pie.pack(side="bottom", fill="x", pady=(10, 0))
        Boton(pie, "Guardar cambios" if objeto else "Guardar", self._guardar).pack(side="right")
        if objeto:
            Boton(pie, "Eliminar", self._eliminar, "peligro").pack(side="left")
            Boton(pie, "Cancelar", self.nuevo, "secundario").pack(side="right", padx=(0, 8))
        # Con scroll: si la pantalla es baja, el formulario no se corta.
        desplazable = ListaDesplazable(self.panel, alto=100)
        desplazable.pack(fill="both", expand=True)
        zona = desplazable.interior
        zona.configure(padx=2)
        self.construir_formulario(zona, objeto)

    def _guardar(self):
        try:
            mensaje = self.guardar_datos(self.seleccionado)
        except ValueError as error:
            avisar(self.app, str(error), "error")
            return
        if mensaje is None:
            return
        avisar(self.app, mensaje)
        self.cargar()
        self.nuevo()

    def _eliminar(self):
        objeto = self.seleccionado
        if not preguntar(self.app, f"¿Eliminar {self.singular}?",
                         f"«{objeto.nombre}» dejará de aparecer para reservar. No se borra: "
                         "podrás recuperarlo desde la pestaña Eliminados.",
                         "Sí, eliminar", peligro=True):
            return
        try:
            self.repositorio.ocultar(objeto.id)
        except ValueError as error:
            avisar(self.app, str(error), "error")
            return
        self.cargar()
        self.nuevo()
        avisar(self.app, f"Se eliminó «{objeto.nombre}».", "info",
               accion=("Deshacer", lambda: self._recuperar(objeto)))

    def _recuperar(self, objeto):
        try:
            self.repositorio.recuperar(objeto.id)
        except ValueError as error:
            avisar(self.app, str(error), "error")
            return
        avisar(self.app, f"Se recuperó «{objeto.nombre}».")
        if self.winfo_exists():
            self.cargar()
            if not self.activos:
                self._panel_recuperar(None)

    def _panel_recuperar(self, objeto):
        self._limpiar_panel()
        texto(self.panel, f"{self.plural.capitalize()} eliminados", 14, "bold").pack(
            anchor="w", pady=(0, 10))
        if objeto is None:
            texto(self.panel, f"Selecciona uno en la tabla para recuperarlo. Al recuperarlo "
                  f"vuelve a quedar disponible.", 10, color=E.TEXTO_SUAVE,
                  wraplength=self.ancho_panel - 50).pack(anchor="w")
            return
        texto(self.panel, objeto.nombre, 12, "bold", wraplength=self.ancho_panel - 50).pack(
            anchor="w")
        Boton(self.panel, "⟲  Recuperar", lambda: self._recuperar(objeto)).pack(
            anchor="w", pady=(12, 0))


# ======================================================================
# Destinos
# ======================================================================

class VistaDestinos(VistaCrud):
    titulo = "Destinos"
    subtitulo = "Lugares que se pueden incluir en los paquetes, con su precio por persona."
    singular = "destino"
    plural = "destinos"
    columnas = [("nombre", "Nombre", 150, "w"), ("descripcion", "Descripción", 230, "w"),
                ("precio", "Precio por persona", 130, "e")]

    @property
    def repositorio(self):
        return self.app.destinos

    def listar(self, activos):
        return self.app.destinos.listar(activos=activos)

    def fila(self, destino):
        return destino.nombre, destino.descripcion, E.pesos(destino.precio)

    def construir_formulario(self, zona, destino):
        # El nombre se revisa en el repositorio: así avisa al tiro si ya existe otro igual.
        self.c_nombre = Campo(zona, "Nombre",
                              lambda t: self.app.destinos.revisar_nombre(t, destino),
                              largo_maximo=60, valor=destino.nombre if destino else "")
        self.c_descripcion = Campo(zona, "Descripción",
                                   lambda t: validar_texto(t, "la descripción",
                                                           LARGO_DESCRIPCION),
                                   largo_maximo=200,
                                   valor=destino.descripcion if destino else "")
        self.c_precio = Campo(zona, "Precio por persona", validar_numero(), solo_numeros=True,
                              largo_maximo=9, mostrar_valido=E.pesos,
                              ayuda="Solo números, sin puntos. Ejemplo: 350000",
                              valor=str(destino.precio) if destino else "")
        for campo in (self.c_nombre, self.c_descripcion, self.c_precio):
            campo.pack(fill="x", pady=(0, 8))
        if destino:
            texto(zona, "Si cambias el precio, los paquetes ya creados mantienen el suyo.", 9,
                  color=E.TEXTO_SUAVE, wraplength=self.ancho_panel - 50).pack(anchor="w")
        self.c_nombre.foco()

    def guardar_datos(self, destino):
        if not revisar_campos(self.app, [self.c_nombre, self.c_descripcion, self.c_precio]):
            return None
        datos = (self.c_nombre.valor(), self.c_descripcion.valor(), self.c_precio.valor())
        if destino:
            self.app.destinos.modificar(destino.id, *datos)
            return "Destino modificado."
        self.app.destinos.crear(self.app.usuario.id, *datos)
        return "Destino creado."


# ======================================================================
# Paquetes
# ======================================================================

class VistaPaquetes(VistaCrud):
    titulo = "Paquetes"
    subtitulo = "Combina destinos, define fechas y cupos. El precio sugerido es la suma " \
                "de los destinos (calcular_costo)."
    singular = "paquete"
    plural = "paquetes"
    ancho_panel = 430
    columnas = [("nombre", "Nombre", 120, "w"), ("fechas", "Fechas", 150, "w"),
                ("destinos", "Destinos", 110, "w"), ("cupos", "Cupos", 50, "center"),
                ("precio", "Precio", 90, "e")]

    @property
    def repositorio(self):
        return self.app.paquetes

    def listar(self, activos):
        return self.app.paquetes.listar(activos=activos)

    def fila(self, paquete):
        return (paquete.nombre,
                f"{E.fecha_corta(paquete.fecha_inicio)} → {E.fecha_corta(paquete.fecha_termino)}",
                ", ".join(d.nombre for d in paquete.destinos), paquete.cupos,
                E.pesos(paquete.precio))

    def construir_formulario(self, zona, paquete):
        hoy = date.today().isoformat()
        self.c_nombre = Campo(zona, "Nombre del paquete",
                              lambda t: validar_texto(t, "el nombre del paquete"),
                              largo_maximo=80,
                              valor=paquete.nombre if paquete else "")
        self.c_nombre.pack(fill="x", pady=(0, 6))

        cabecera = tk.Frame(zona, bg=E.PANEL)
        cabecera.pack(fill="x")
        texto(cabecera, "Destinos del paquete", 9, "bold", color=E.TEXTO_SUAVE).pack(side="left")
        self.filtro_destinos = tk.StringVar()
        tk.Entry(cabecera, textvariable=self.filtro_destinos, width=16, bg=E.PANEL_2,
                 fg=E.TEXTO, insertbackground=E.TEXTO, relief="flat",
                 font=E.letra(9)).pack(side="right", ipady=2)
        texto(cabecera, "Buscar:", 9, color=E.TEXTO_SUAVE).pack(side="right", padx=4)
        self.lista_destinos = ListaDesplazable(zona, alto=110)
        self.lista_destinos.pack(fill="x", pady=(4, 0))
        actuales = {d.id for d in paquete.destinos} if paquete else set()
        # Una marca por destino; solo se dibujan los que caben (ver _pintar_destinos).
        self.marcas = [(destino, tk.IntVar(value=int(destino.id in actuales)))
                       for destino in self.app.destinos.listar()]
        self.filtro_destinos.trace_add("write", lambda *_: self._pintar_destinos())
        self._pintar_destinos()
        self.error_destinos = texto(zona, "", 9, color=E.ERROR)
        self.error_destinos.pack(anchor="w")

        fechas = tk.Frame(zona, bg=E.PANEL)
        fechas.pack(fill="x", pady=(4, 0))
        # Un paquete que ya empezó puede conservar su fecha de inicio (igual que en la consola).
        minimo_inicio = min(hoy, paquete.fecha_inicio) if paquete else hoy
        self.f_inicio = CampoFecha(fechas, "Fecha de inicio", lambda: minimo_inicio,
                                   paquete.fecha_inicio if paquete else None,
                                   al_cambiar=lambda: self.f_termino.revisar())
        self.f_termino = CampoFecha(fechas, "Fecha de término", lambda: self.f_inicio.valor_iso,
                                    paquete.fecha_termino if paquete else None)
        self.f_inicio.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.f_termino.grid(row=0, column=1, sticky="ew")
        fechas.columnconfigure((0, 1), weight=1, uniform="fechas")

        numeros = tk.Frame(zona, bg=E.PANEL)
        numeros.pack(fill="x", pady=(4, 0))
        self.c_cupos = Campo(numeros, "Cupos" if not paquete else "Cupos que quedan",
                             validar_numero(minimo=0 if paquete else 1), solo_numeros=True,
                             largo_maximo=5, valor=str(paquete.cupos) if paquete else "", ancho=8)
        self.c_precio = Campo(numeros, "Precio por persona", validar_numero(minimo=1),
                              solo_numeros=True,
                              largo_maximo=9, mostrar_valido=E.pesos, ancho=12,
                              valor=str(paquete.precio) if paquete else "",
                              al_cambiar=self._sugerir)
        self.c_cupos.grid(row=0, column=0, sticky="new", padx=(0, 10))
        self.c_precio.grid(row=0, column=1, sticky="new")
        numeros.columnconfigure(0, weight=1, uniform="numeros")
        numeros.columnconfigure(1, weight=2, uniform="numeros")

        sugerencia = tk.Frame(zona, bg=E.PANEL_2, padx=10, pady=6)
        sugerencia.pack(fill="x", pady=(2, 0))
        self.texto_sugerencia = tk.Label(sugerencia, bg=E.PANEL_2, fg=E.TEXTO_SUAVE,
                                         font=E.letra(9), anchor="w")
        self.texto_sugerencia.pack(side="left")
        self.boton_sugerencia = Boton(sugerencia, "Usar", self._usar_sugerencia, "secundario")
        self.boton_sugerencia.pack(side="right")
        self._sugerir()

    def _pintar_destinos(self):
        lista = self.lista_destinos
        lista.limpiar()
        if not self.marcas:
            texto(lista.interior, "No hay destinos. Crea uno en la sección Destinos.", 9,
                  color=E.AVISO).pack(anchor="w")
            return
        buscado = E.sin_tildes(self.filtro_destinos.get().strip())
        # Primero los elegidos (siempre visibles), después los que coinciden con la búsqueda.
        visibles = sorted((m for m in self.marcas
                           if m[1].get() or buscado in E.sin_tildes(m[0].nombre)),
                          key=lambda m: not m[1].get())
        for destino, marcado in visibles[:MAXIMO_TARJETAS]:
            tk.Checkbutton(lista.interior, text=f"{destino.nombre}   {E.pesos(destino.precio)}",
                           variable=marcado, command=self._sugerir, bg=E.PANEL, fg=E.TEXTO,
                           selectcolor=E.PANEL_2, activebackground=E.PANEL,
                           activeforeground=E.TEXTO, font=E.letra(10), anchor="w",
                           cursor="hand2").pack(fill="x")
        if len(visibles) > MAXIMO_TARJETAS:
            texto(lista.interior, f"… y {len(visibles) - MAXIMO_TARJETAS} más. Usa «Buscar».",
                  9, color=E.TEXTO_SUAVE).pack(anchor="w")

    def _elegidos(self):
        return [destino for destino, marcado in self.marcas if marcado.get()]

    def _suma(self):
        # El mismo cálculo que la clase PaqueteTuristico (calcular_costo).
        return PaqueteTuristico("", "", "", 0, 0, self._elegidos()).calcular_costo()

    def _sugerir(self):
        if not hasattr(self, "texto_sugerencia"):
            return  # el formulario todavía se está construyendo
        elegidos = self._elegidos()
        if elegidos:
            self.error_destinos.config(text="")
        suma = self._suma()
        self.texto_sugerencia.config(text=f"Suma de los destinos: {E.pesos(suma)}"
                                     if elegidos else "Elige destinos para ver el precio sugerido.")
        self.boton_sugerencia.activar(bool(elegidos) and self.c_precio.valor() != suma)

    def _usar_sugerencia(self):
        self.c_precio.poner(str(self._suma()))

    def guardar_datos(self, paquete):
        bien = revisar_campos(self.app, [self.c_nombre, self.f_inicio, self.f_termino,
                                         self.c_cupos, self.c_precio])
        ids = [destino.id for destino in self._elegidos()]
        if not ids:
            self.error_destinos.config(text="Elige al menos un destino.")
            if bien:
                avisar(self.app, "El paquete debe tener al menos un destino.", "error")
            return None
        if not bien:
            return None
        datos = (self.c_nombre.valor(), self.f_inicio.valor_iso, self.f_termino.valor_iso,
                 self.c_cupos.valor(), self.c_precio.valor(), ids)
        if paquete:
            self.app.paquetes.modificar(paquete.id, *datos)
            return "Paquete modificado."
        self.app.paquetes.crear(self.app.usuario.id, *datos)
        return "Paquete creado."


# ======================================================================
# Costos asociados
# ======================================================================

class VistaCostos(VistaCrud):
    titulo = "Costos asociados"
    subtitulo = "Extras opcionales de cada paquete (seguro, traslado...). Se cobran por persona."
    singular = "costo"
    plural = "costos"
    columnas = [("nombre", "Nombre", 260, "w"), ("monto", "Monto por persona", 160, "e")]

    def zona_superior(self):
        self.lista_paquetes = self.app.paquetes.listar()
        self.paquete = self.lista_paquetes[0] if self.lista_paquetes else None
        fila = tk.Frame(self, bg=E.FONDO)
        fila.pack(fill="x", pady=(14, 0))
        texto(fila, "Paquete:", 10, "bold").pack(side="left", padx=(0, 10))
        if not self.lista_paquetes:
            texto(fila, "Primero crea un paquete en la sección Paquetes.", 10,
                  color=E.AVISO).pack(side="left")
            return
        nombres = [f"{p.nombre}  ({E.fecha_corta(p.fecha_inicio)})" for p in self.lista_paquetes]
        self.combo = ttk.Combobox(fila, values=nombres, state="readonly", width=48,
                                  font=E.letra(10))
        self.combo.current(0)
        self.combo.pack(side="left")
        self.combo.bind("<<ComboboxSelected>>", self._cambiar_paquete)

    def _cambiar_paquete(self, _evento):
        self.paquete = self.lista_paquetes[self.combo.current()]
        self.cargar()
        if self.activos:
            self.nuevo()
        else:
            self._panel_recuperar(None)

    @property
    def repositorio(self):
        return self.app.costos

    def listar(self, activos):
        return self.app.costos.listar(self.paquete.id, activos=activos) if self.paquete else []

    def fila(self, costo):
        return costo.nombre, E.pesos(costo.monto)

    def construir_formulario(self, zona, costo):
        if self.paquete is None:
            texto(zona, "No hay paquetes todavía.", 10, color=E.TEXTO_SUAVE).pack(anchor="w")
            self.c_nombre = self.c_monto = None
            return
        texto(zona, f"Para: {self.paquete.nombre}", 10, color=E.INFO,
              wraplength=self.ancho_panel - 50).pack(anchor="w", pady=(0, 8))
        self.c_nombre = Campo(zona, "Nombre del costo",
                              lambda t: validar_texto(t, "el nombre del costo"),
                              largo_maximo=60,
                              ayuda="Ejemplo: Seguro de viaje",
                              valor=costo.nombre if costo else "")
        self.c_monto = Campo(zona, "Monto por persona", validar_numero(), solo_numeros=True,
                             largo_maximo=9, mostrar_valido=E.pesos,
                             valor=str(costo.monto) if costo else "")
        self.c_nombre.pack(fill="x", pady=(0, 8))
        self.c_monto.pack(fill="x")
        self.c_nombre.foco()

    def guardar_datos(self, costo):
        if self.paquete is None:
            avisar(self.app, "Primero crea un paquete.", "error")
            return None
        if not revisar_campos(self.app, [self.c_nombre, self.c_monto]):
            return None
        if costo:
            self.app.costos.modificar(costo.id, self.c_nombre.valor(), self.c_monto.valor())
            return "Costo modificado."
        self.app.costos.crear(self.paquete.id, self.c_nombre.valor(), self.c_monto.valor())
        return "Costo agregado al paquete."


# ======================================================================
# Usuarios
# ======================================================================

class VistaUsuarios(tk.Frame):
    def __init__(self, padre, app):
        super().__init__(padre, bg=E.FONDO)
        self.app = app
        encabezado(self, "Usuarios", "Crea cuentas para agentes de ventas y administradores.")
        cuerpo = tk.Frame(self, bg=E.FONDO)
        cuerpo.pack(fill="both", expand=True, pady=(16, 0))
        cuerpo.columnconfigure(0, weight=3, uniform="usuarios")
        cuerpo.columnconfigure(1, weight=2, uniform="usuarios")

        formulario = Tarjeta(cuerpo)
        formulario.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        texto(formulario, "Nuevo usuario", 13, "bold").pack(anchor="w", pady=(0, 10))

        def clave_valida(contenido):
            problema = problema_de_clave(contenido)
            if problema:
                raise ValueError(problema)
            return contenido

        def igual_a_la_clave(contenido):
            if contenido != self.c_clave.var.get():
                raise ValueError("Las contraseñas no coinciden.")
            return contenido

        self.c_usuario = Campo(formulario, "Nombre de usuario", app.usuarios.validar_nombre_nuevo,
                               ayuda="Sin espacios ni tildes. Ejemplo: ana.rojas",
                               largo_maximo=LARGO_MAXIMO_USUARIO)
        self.c_usuario.pack(fill="x", pady=(0, 8))
        texto(formulario, "Rol", 9, "bold", color=E.TEXTO_SUAVE).pack(anchor="w")
        self.rol = Segmentado(formulario, [("agente", "Agente de ventas"),
                                           ("administrador", "Administrador")], inicial="agente")
        self.rol.pack(anchor="w", pady=(4, 12))
        self.c_clave = Campo(formulario, "Contraseña", clave_valida, oculto=True,
                             largo_maximo=LARGO_MAXIMO_CLAVE_BYTES, al_cambiar=self._revisar)
        self.c_clave.pack(fill="x", pady=(0, 8))
        self.c_repetir = Campo(formulario, "Repite la contraseña", igual_a_la_clave, oculto=True,
                               largo_maximo=LARGO_MAXIMO_CLAVE_BYTES, al_cambiar=self._revisar)
        self.c_repetir.pack(fill="x")

        self.reglas = tk.Frame(formulario, bg=E.PANEL)
        self.reglas.pack(anchor="w", pady=(8, 12))
        Boton(formulario, "Crear usuario", self.guardar).pack(anchor="w")
        self._revisar()

        ayuda = Tarjeta(cuerpo)
        ayuda.grid(row=0, column=1, sticky="nsew")
        texto(ayuda, "Sobre los roles", 13, "bold").pack(anchor="w", pady=(0, 8))
        for titulo, detalle in [
            ("Agente de ventas", "Consulta paquetes, registra clientes, hace reservas, las "
                                 "anula y registra ventas."),
            ("Administrador", "Además administra destinos, paquetes, costos, usuarios y ve el "
                              "historial completo."),
            ("Seguridad", "La contraseña se guarda solo como hash bcrypt: nadie puede leerla, "
                          "ni siquiera un administrador."),
        ]:
            texto(ayuda, titulo, 10, "bold").pack(anchor="w", pady=(8, 0))
            texto(ayuda, detalle, 9, color=E.TEXTO_SUAVE, wraplength=300).pack(anchor="w")

    def _revisar(self):
        """Lista de requisitos que se pone verde a medida que se cumplen."""
        if not hasattr(self, "reglas"):
            return
        self.c_repetir.revisar()
        clave = self.c_clave.var.get()
        requisitos = [
            (len(clave) >= LARGO_MINIMO_CLAVE, f"Al menos {LARGO_MINIMO_CLAVE} caracteres"),
            (bool(clave) and not clave_muy_larga(clave),
             f"Máximo {LARGO_MAXIMO_CLAVE_BYTES} bytes (las tildes y la ñ cuentan doble)"),
            (any(c.isalpha() for c in clave) and any(c.isdigit() for c in clave),
             "Tiene letras y números"),
            (bool(clave) and clave == self.c_repetir.var.get(), "Las dos contraseñas coinciden"),
        ]
        for hijo in self.reglas.winfo_children():
            hijo.destroy()
        for cumple, regla in requisitos:
            texto(self.reglas, f"{'✓' if cumple else '○'}  {regla}", 9,
                  color=E.EXITO if cumple else E.TEXTO_SUAVE).pack(anchor="w")

    def guardar(self):
        if not revisar_campos(self.app, [self.c_usuario, self.c_clave, self.c_repetir]):
            return
        try:
            nuevo = self.app.usuarios.crear(self.c_usuario.valor(), self.c_clave.var.get(),
                                            self.rol.valor)
        except ValueError as error:
            avisar(self.app, str(error), "error")
            return
        for campo in (self.c_usuario, self.c_clave, self.c_repetir):
            campo.limpiar()
        avisar(self.app, f"Usuario creado: {nuevo.describir()}")
