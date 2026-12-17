"""Pantallas que usan todos (agentes y administradores): inicio, catálogo,
nueva reserva, reservas y ventas, y clientes.

Cada pantalla es un tk.Frame. Recibe "app" (la ventana principal), que tiene la
sesión (app.usuario) y los repositorios (app.paquetes, app.reservas, ...).
Ninguna pantalla escribe SQL: todo pasa por los mismos repositorios de la consola.
"""
import tkinter as tk
from datetime import date

from dominio.cliente import validar_correo, validar_rut, validar_telefono
from dominio.validaciones import (
    LARGO_CORREO, LARGO_DESCRIPCION, validar_nombre_persona, validar_texto,
)
from gui import estilo as E
from gui.componentes import (
    MAXIMO_TARJETAS, Boton, Campo, Dialogo, ListaDesplazable, PaseReserva, Ruta, Segmentado,
    Tarjeta, avisar, aviso_limite, chip_cupos, crear_tabla, encabezado, hacer_clickeable, preguntar,
    revisar_campos, texto, titulo_paso, vacio,
)
from infraestructura.venta_repositorio import METODOS_PAGO

NOMBRES_PAGO = {"efectivo": "Efectivo", "debito": "Débito", "credito": "Crédito",
                "transferencia": "Transferencia"}
NOMBRES_ESTADO = {"confirmada": "Confirmada", "vendida": "Vendida", "anulada": "Anulada"}


def fechas_paquete(paquete):
    dias = E.dias_de_viaje(paquete.fecha_inicio, paquete.fecha_termino)
    return (f"{E.fecha_corta(paquete.fecha_inicio)} → {E.fecha_corta(paquete.fecha_termino)}"
            f"  ·  {dias} día{'s' if dias != 1 else ''}")


def nombres_destinos(paquete):
    return "  ·  ".join(destino.nombre for destino in paquete.destinos)


# ======================================================================
# Inicio
# ======================================================================

class VistaInicio(tk.Frame):
    def __init__(self, padre, app):
        super().__init__(padre, bg=E.FONDO)
        disponibles = app.paquetes.disponibles()
        historial = app.reservas.historial()
        confirmadas = [r for r in historial if r.estado == "confirmada"]
        vendidas = [r for r in historial if r.estado == "vendida"]

        encabezado(self, f"Hola, {app.usuario.nombre_usuario}",
                   E.fecha_larga(date.today()).capitalize())

        cifras = tk.Frame(self, bg=E.FONDO)
        cifras.pack(fill="x", pady=(18, 18))
        ultima = (("Total vendido", E.pesos(sum(r.total_vendido or 0 for r in vendidas)))
                  if app.usuario.es_administrador() else ("Reservas vendidas", len(vendidas)))
        datos = [
            ("Paquetes para reservar", len(disponibles), E.ACENTO),
            ("Cupos libres", sum(p.cupos for p in disponibles), E.INFO),
            ("Reservas por vender", len(confirmadas), E.AVISO),
            (ultima[0], ultima[1], E.EXITO),
        ]
        for columna, (titulo, valor, color) in enumerate(datos):
            tarjeta = Tarjeta(cifras)
            tarjeta.grid(row=0, column=columna, sticky="nsew", padx=(0 if columna == 0 else 12, 0))
            cifras.columnconfigure(columna, weight=1, uniform="cifras")
            tk.Frame(tarjeta, bg=color, height=4, width=36).pack(anchor="w", pady=(0, 10))
            texto(tarjeta, str(valor), 20, "bold").pack(anchor="w")
            texto(tarjeta, titulo, 10, color=E.TEXTO_SUAVE).pack(anchor="w")

        abajo = tk.Frame(self, bg=E.FONDO)
        abajo.pack(fill="both", expand=True)
        abajo.columnconfigure(0, weight=3, uniform="abajo")
        abajo.columnconfigure(1, weight=2, uniform="abajo")
        abajo.rowconfigure(0, weight=1)

        acciones = tk.Frame(abajo, bg=E.FONDO)
        acciones.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        texto(acciones, "¿Qué quieres hacer?", 13, "bold").pack(anchor="w", pady=(0, 8))
        rejilla = tk.Frame(acciones, bg=E.FONDO)
        rejilla.pack(fill="both", expand=True)
        opciones = [
            ("✈", "Nueva reserva", "Paquete, cliente y pasajeros, paso a paso.", "reservar"),
            ("☺", "Registrar cliente", "Antes de reservar, el cliente debe existir.",
             "clientes"),
            ("$", "Vender una reserva", "Cobra una reserva y entrega el recibo.", "reservas"),
            ("⛰", "Ver paquetes", "Fechas, destinos, precios y cupos.", "catalogo"),
        ]
        for indice, (icono, titulo, detalle, destino) in enumerate(opciones):
            tarjeta = Tarjeta(rejilla, relleno=16)
            tarjeta.grid(row=indice // 2, column=indice % 2, sticky="nsew",
                         padx=(0, 10) if indice % 2 == 0 else 0, pady=(0, 10))
            rejilla.columnconfigure(indice % 2, weight=1, uniform="acciones")
            texto(tarjeta, icono, 20, "bold", color=E.ACENTO).pack(anchor="w")
            texto(tarjeta, titulo, 12, "bold").pack(anchor="w", pady=(4, 0))
            texto(tarjeta, detalle, 9, color=E.TEXTO_SUAVE, wraplength=230).pack(anchor="w")
            hacer_clickeable(tarjeta, lambda d=destino: app.ir_a(d))
            tarjeta.bind("<Enter>", lambda _e, t=tarjeta: t.config(highlightbackground=E.ACENTO))
            tarjeta.bind("<Leave>", lambda _e, t=tarjeta: t.config(highlightbackground=E.BORDE))

        salidas = Tarjeta(abajo)
        salidas.grid(row=0, column=1, sticky="nsew")
        texto(salidas, "Próximas salidas", 13, "bold").pack(anchor="w", pady=(0, 8))
        proximas = sorted(disponibles, key=lambda p: p.fecha_inicio)[:5]
        if not proximas:
            texto(salidas, "No hay paquetes con cupos por ahora.", 10,
                  color=E.TEXTO_SUAVE).pack(anchor="w")
        for paquete in proximas:
            fila = tk.Frame(salidas, bg=E.PANEL)
            fila.pack(fill="x", pady=5)
            chip_cupos(fila, paquete).pack(side="right")
            texto(fila, E.cortar(paquete.nombre, 28), 10, "bold").pack(anchor="w")
            texto(fila, f"Sale el {E.fecha_corta(paquete.fecha_inicio)}", 9,
                  color=E.TEXTO_SUAVE).pack(anchor="w")
            hacer_clickeable(fila, lambda p=paquete: app.ir_a("reservar", paquete_id=p.id))


# ======================================================================
# Catálogo de paquetes y destinos
# ======================================================================

class VistaCatalogo(tk.Frame):
    def __init__(self, padre, app):
        super().__init__(padre, bg=E.FONDO)
        self.app = app
        self.modo = "paquetes"
        hoy = date.today().isoformat()
        # Primero los que se pueden reservar, después el resto.
        self.paquetes = sorted(app.paquetes.listar(),
                               key=lambda p: (not (p.cupos > 0 and p.fecha_inicio >= hoy),
                                              p.fecha_inicio))
        self.destinos = app.destinos.listar()

        encabezado(self, "Paquetes y destinos",
                   "Busca por nombre del paquete o de un destino. Puedes reservar desde aquí.")
        barra = tk.Frame(self, bg=E.FONDO)
        barra.pack(fill="x", pady=(14, 6))
        self.busqueda = Campo(barra, "Buscar", opcional=True, marcar_valido=False,
                              largo_maximo=60, al_cambiar=self.pintar, ancho=36)
        self.busqueda.pack(side="left")
        Segmentado(barra, [("paquetes", "Paquetes"), ("destinos", "Destinos")],
                   self._cambiar_modo, "paquetes").pack(side="right", anchor="s", pady=(0, 18))
        self.lista = ListaDesplazable(self, alto=400)
        self.lista.pack(fill="both", expand=True)
        self.pintar()
        self.busqueda.foco()

    def _cambiar_modo(self, modo):
        self.modo = modo
        self.pintar()

    def pintar(self):
        self.lista.limpiar()
        buscado = E.sin_tildes(self.busqueda.var.get().strip())
        if self.modo == "paquetes":
            encontrados = [p for p in self.paquetes if buscado in E.sin_tildes(
                p.nombre + " " + " ".join(d.nombre for d in p.destinos))]
            for paquete in encontrados[:MAXIMO_TARJETAS]:
                self._tarjeta_paquete(paquete)
        else:
            encontrados = [d for d in self.destinos
                           if buscado in E.sin_tildes(d.nombre + " " + d.descripcion)]
            for destino in encontrados[:MAXIMO_TARJETAS]:
                self._tarjeta_destino(destino)
        aviso_limite(self.lista.interior, len(encontrados))
        if not encontrados:
            vacio(self.lista.interior, "No se encontró nada con esa búsqueda."
                  if buscado else f"Todavía no hay {self.modo}.")

    def _tarjeta_paquete(self, paquete):
        tarjeta = Tarjeta(self.lista.interior)
        tarjeta.pack(fill="x", pady=(0, 10), padx=(0, 10))
        arriba = tk.Frame(tarjeta, bg=E.PANEL)
        arriba.pack(fill="x")
        chip_cupos(arriba, paquete).pack(side="right")
        texto(arriba, paquete.nombre, 14, "bold").pack(side="left")
        texto(tarjeta, fechas_paquete(paquete), 10, color=E.TEXTO_SUAVE).pack(anchor="w")
        texto(tarjeta, "⛰  " + nombres_destinos(paquete), 10, color=E.INFO,
              wraplength=760).pack(anchor="w", pady=(6, 0))
        extras = self.app.costos.listar(paquete.id)
        if extras:
            lista = ", ".join(f"{c.nombre} (+{E.pesos(c.monto)})" for c in extras)
            texto(tarjeta, f"Extras opcionales: {lista}", 9, color=E.TEXTO_SUAVE,
                  wraplength=760).pack(anchor="w", pady=(2, 0))
        abajo = tk.Frame(tarjeta, bg=E.PANEL)
        abajo.pack(fill="x", pady=(10, 0))
        texto(abajo, E.pesos(paquete.precio), 16, "bold", color=E.ACENTO).pack(side="left")
        texto(abajo, " por persona", 10, color=E.TEXTO_SUAVE).pack(side="left", anchor="s",
                                                                    pady=(0, 3))
        se_puede = paquete.cupos > 0 and paquete.fecha_inicio >= date.today().isoformat()
        if se_puede:
            Boton(abajo, "Reservar  ▶", lambda: self.app.ir_a("reservar", paquete_id=paquete.id)
                  ).pack(side="right")

    def _tarjeta_destino(self, destino):
        tarjeta = Tarjeta(self.lista.interior)
        tarjeta.pack(fill="x", pady=(0, 10), padx=(0, 10))
        arriba = tk.Frame(tarjeta, bg=E.PANEL)
        arriba.pack(fill="x")
        texto(arriba, E.pesos(destino.precio), 13, "bold", color=E.ACENTO).pack(side="right")
        texto(arriba, "⛰  " + destino.nombre, 13, "bold").pack(side="left")
        texto(tarjeta, destino.descripcion, 10, color=E.TEXTO_SUAVE, wraplength=760).pack(
            anchor="w", pady=(4, 0))
        en = [p.nombre for p in self.paquetes if any(d.id == destino.id for d in p.destinos)]
        if en:
            texto(tarjeta, "Está en: " + ", ".join(en), 9, color=E.INFO, wraplength=760).pack(
                anchor="w", pady=(4, 0))


# ======================================================================
# Nueva reserva (paso a paso)
# ======================================================================

PASOS_RESERVA = ["Paquete", "Cliente", "Pasajeros", "Confirmar"]


class VistaReservar(tk.Frame):
    """Asistente de 4 pasos. Nada se guarda hasta apretar "Confirmar reserva"."""

    def __init__(self, padre, app, paquete_id=None, rut=None):
        super().__init__(padre, bg=E.FONDO)
        self.app = app
        self.disponibles = app.paquetes.disponibles()
        self.paquete = next((p for p in self.disponibles if p.id == paquete_id), None)
        self.cliente = app.clientes.buscar_por_rut(rut) if rut else None
        self.personas = 1
        self.form_cliente = None  # formulario de cliente nuevo, si está abierto
        self.confirmada = False  # evita guardar dos veces la misma reserva

        encabezado(self, "Nueva reserva",
                   "Puedes volver a un paso anterior cuando quieras. Nada se guarda hasta "
                   "confirmar.")
        self.ruta = Ruta(self, PASOS_RESERVA, al_tocar=self.ir_paso)
        self.ruta.pack(fill="x", pady=(10, 6))

        cuerpo = tk.Frame(self, bg=E.FONDO)
        cuerpo.pack(fill="both", expand=True)
        self.resumen = Tarjeta(cuerpo, width=E.px(310))
        self.resumen.pack(side="right", fill="y", padx=(16, 0))
        self.resumen.pack_propagate(False)
        izquierda = Tarjeta(cuerpo)
        izquierda.pack(side="left", fill="both", expand=True)
        self.pie = tk.Frame(izquierda, bg=E.PANEL)
        self.pie.pack(side="bottom", fill="x", pady=(12, 0))
        self.zona = tk.Frame(izquierda, bg=E.PANEL)
        self.zona.pack(fill="both", expand=True)

        self.boton_atras = Boton(self.pie, "◀  Atrás", self.atras, "secundario")
        self.boton_atras.pack(side="left")
        self.boton_seguir = Boton(self.pie, "Siguiente  ▶", self.seguir)
        self.boton_seguir.pack(side="right")
        self.pista = texto(self.pie, "", 9, color=E.TEXTO_SUAVE)
        self.pista.pack(side="right", padx=12)

        if not self.disponibles:
            vacio(self.zona, "No hay paquetes con cupos disponibles para reservar.",
                  ("Ver paquetes", lambda: app.ir_a("catalogo"), "secundario"))
            self.pie.pack_forget()
            self.paso = 0
            self._pintar_resumen()
            return
        self.ir_paso(1 if self.paquete else 0)

    # --- navegación entre pasos ---
    def ir_paso(self, paso):
        if self.confirmada:
            return
        self.paso = paso
        self.form_cliente = None
        self.ruta.mover(paso)
        for hijo in self.zona.winfo_children():
            hijo.destroy()
        [self._paso_paquete, self._paso_cliente, self._paso_personas, self._paso_confirmar][paso]()
        self.boton_atras.activar(paso > 0)
        self.boton_seguir.config(text="Confirmar reserva  ✓" if paso == 3 else "Siguiente  ▶")
        self._actualizar()

    def _falta(self):
        """Qué le falta al paso actual para poder seguir ("" si nada)."""
        if self.paso == 0 and self.paquete is None:
            return "Elige un paquete para continuar."
        if self.paso == 1 and self.cliente is None and self.form_cliente is None:
            return "Escribe el RUT de un cliente registrado, o regístralo."
        return ""

    def _actualizar(self):
        falta = self._falta()
        if self.paso == 1:
            nuevo = self.cliente is None and self.form_cliente is not None
            self.boton_seguir.config(text="Guardar cliente y seguir  ▶" if nuevo
                                     else "Siguiente  ▶")
        self.boton_seguir.activar(not falta)
        self.pista.config(text=falta)
        self._pintar_resumen()

    def seguir(self):
        if self.confirmada or self._falta():
            return
        if self.paso == 3:
            self._confirmar()
        elif self.paso == 1 and self.cliente is None:
            # El formulario de cliente nuevo está abierto: se guarda y, si sale bien,
            # _cliente_creado avanza al paso 3. Si falta algo, se marca en rojo.
            self.form_cliente.guardar()
        else:
            self.ir_paso(self.paso + 1)

    def atras(self):
        if self.paso > 0:
            self.ir_paso(self.paso - 1)

    # --- paso 1: paquete ---
    def _paso_paquete(self):
        titulo_paso(self.zona, "¿Qué paquete quiere el cliente?",
                    "Solo aparecen paquetes con cupos y que todavía no salen.")
        self.buscar_paquete = Campo(self.zona, "Buscar", opcional=True, marcar_valido=False,
                                    largo_maximo=60, al_cambiar=self._pintar_paquetes, ancho=30)
        self.buscar_paquete.pack(anchor="w")
        self.lista_paquetes = ListaDesplazable(self.zona, alto=260)
        self.lista_paquetes.pack(fill="both", expand=True)
        self._pintar_paquetes()

    def _pintar_paquetes(self):
        lista = self.lista_paquetes
        lista.limpiar()
        buscado = E.sin_tildes(self.buscar_paquete.var.get().strip())
        encontrados = [p for p in self.disponibles
                       if buscado in E.sin_tildes(p.nombre + " " + nombres_destinos(p))]
        aviso_limite(lista.interior, len(encontrados))
        self.filas_paquete = {}
        for paquete in encontrados[:MAXIMO_TARJETAS]:
            fila = tk.Frame(lista.interior, bg=E.PANEL_2, highlightthickness=2, padx=14, pady=10)
            fila.pack(fill="x", pady=4, padx=(0, 8))
            marca = texto(fila, "", 14, "bold", color=E.ACENTO)
            marca.pack(side="left", padx=(0, 12))
            derecha = tk.Frame(fila, bg=E.PANEL_2)
            derecha.pack(side="right")
            texto(derecha, E.pesos(paquete.precio), 12, "bold", color=E.ACENTO).pack(anchor="e")
            chip_cupos(derecha, paquete).pack(anchor="e", pady=(2, 0))
            texto(fila, paquete.nombre, 12, "bold").pack(anchor="w")
            texto(fila, fechas_paquete(paquete), 9, color=E.TEXTO_SUAVE).pack(anchor="w")
            texto(fila, E.cortar(nombres_destinos(paquete), 70), 9, color=E.INFO).pack(anchor="w")
            hacer_clickeable(fila, lambda p=paquete: self._elegir_paquete(p))
            fila.bind("<Double-Button-1>", lambda _e: self.seguir())
            self.filas_paquete[paquete.id] = (fila, marca)
        self._marcar_paquete()

    def _elegir_paquete(self, paquete):
        if self.paquete is not paquete:
            self.personas = 1
        self.paquete = paquete
        self._marcar_paquete()
        self._actualizar()

    def _marcar_paquete(self):
        for paquete_id, (fila, marca) in self.filas_paquete.items():
            elegido = self.paquete is not None and self.paquete.id == paquete_id
            fila.config(highlightbackground=E.ACENTO if elegido else E.PANEL_2,
                        highlightcolor=E.ACENTO if elegido else E.PANEL_2)
            marca.config(text="◉" if elegido else "○",
                         fg=E.ACENTO if elegido else E.TEXTO_SUAVE)

    # --- paso 2: cliente ---
    def _paso_cliente(self):
        titulo_paso(self.zona, "¿Para quién es la reserva?",
                    "Escribe el RUT del cliente. Si todavía no está registrado, puedes "
                    "registrarlo aquí mismo sin perder lo que llevas.")
        self.campo_rut = Campo(self.zona, "RUT del cliente", validar_rut, largo_maximo=12,
                               ayuda="Ejemplo: 12345678-5 (con o sin puntos).",
                               valor=self.cliente.rut if self.cliente else "",
                               al_cambiar=self._buscar_cliente)
        self.campo_rut.pack(anchor="w")
        # Con scroll: el formulario de cliente nuevo puede no caber en pantallas bajas.
        desplazable = ListaDesplazable(self.zona, alto=120)
        desplazable.pack(fill="both", expand=True, pady=(8, 0))
        self.zona_cliente = desplazable.interior
        self._buscar_cliente()
        self.campo_rut.foco()

    def _buscar_cliente(self):
        for hijo in self.zona_cliente.winfo_children():
            hijo.destroy()
        self.form_cliente = None
        rut, error = self.campo_rut.resultado()
        self.cliente = None
        if error is None:
            self.cliente = self.app.clientes.buscar_por_rut(rut)
            if self.cliente:
                ficha_cliente(self.zona_cliente, self.cliente)
            else:
                texto(self.zona_cliente, f"No hay ningún cliente con el RUT {rut}.", 10, "bold",
                      color=E.AVISO).pack(anchor="w", pady=(0, 8))
                Boton(self.zona_cliente, "＋  Registrarlo ahora",
                      lambda: self._formulario_cliente(rut), "secundario").pack(anchor="w")
        self._actualizar()

    def _formulario_cliente(self, rut):
        for hijo in self.zona_cliente.winfo_children():
            hijo.destroy()
        texto(self.zona_cliente, f"Cliente nuevo  ·  RUT {rut}", 11, "bold").pack(
            anchor="w", pady=(0, 6))
        self.form_cliente = FormCliente(self.zona_cliente, self.app, self._cliente_creado,
                                        rut_fijo=rut, con_boton=False)
        self.form_cliente.pack(fill="x", padx=(0, 10))
        self.form_cliente.campos["nombre"].foco()
        self._actualizar()

    def _cliente_creado(self, cliente):
        avisar(self.app, f"Cliente registrado: {cliente.describir()}")
        self.cliente = cliente
        self.ir_paso(2)

    # --- paso 3: pasajeros ---
    def _paso_personas(self):
        titulo_paso(self.zona, "¿Cuántas personas viajan?",
                    f"Quedan {self.paquete.cupos} cupo(s) en «{self.paquete.nombre}». "
                    "No se puede reservar más de eso.")
        fila = tk.Frame(self.zona, bg=E.PANEL)
        fila.pack(anchor="w", pady=10)
        self.boton_menos = Boton(fila, "−", lambda: self._cambiar_personas(-1), "secundario",
                                 tamano=16, width=2)
        self.boton_menos.pack(side="left")
        self.etiqueta_personas = texto(fila, "", 30, "bold", width=3, anchor="center")
        self.etiqueta_personas.pack(side="left", padx=10)
        self.boton_mas = Boton(fila, "+", lambda: self._cambiar_personas(1), "secundario",
                               tamano=16, width=2)
        self.boton_mas.pack(side="left")
        self.aviso_personas = texto(self.zona, "", 10, color=E.AVISO)
        self.aviso_personas.pack(anchor="w")
        self._cambiar_personas(0)

    def _cambiar_personas(self, cambio):
        self.personas = max(1, min(self.paquete.cupos, self.personas + cambio))
        self.etiqueta_personas.config(text=str(self.personas))
        self.boton_menos.activar(self.personas > 1)
        self.boton_mas.activar(self.personas < self.paquete.cupos)
        self.aviso_personas.config(
            text="Llegaste al máximo de cupos disponibles."
            if self.personas == self.paquete.cupos else "")
        self._actualizar()

    # --- paso 4: confirmar ---
    def _paso_confirmar(self):
        titulo_paso(self.zona, "Revisa antes de confirmar",
                    "Al confirmar se descuentan los cupos del paquete.")
        datos = [
            ("Paquete", self.paquete.nombre),
            ("Fechas", fechas_paquete(self.paquete)),
            ("Destinos", nombres_destinos(self.paquete)),
            ("Cliente", self.cliente.describir()),
            ("Personas", str(self.personas)),
            ("Precio por persona", E.pesos(self.paquete.precio)),
        ]
        tabla = tk.Frame(self.zona, bg=E.PANEL)
        tabla.pack(anchor="w", fill="x")
        for fila, (titulo, valor) in enumerate(datos):
            texto(tabla, titulo, 10, color=E.TEXTO_SUAVE).grid(row=fila, column=0, sticky="nw",
                                                               pady=3, padx=(0, 24))
            texto(tabla, valor, 10, "bold", wraplength=440).grid(row=fila, column=1, sticky="w",
                                                                 pady=3)
        texto(self.zona, "Los extras opcionales (seguros, traslados...) se agregan al "
              "registrar la venta.", 9, color=E.TEXTO_SUAVE).pack(anchor="w", pady=(14, 0))
        self.boton_seguir.focus_set()

    def _confirmar(self):
        # Se marca ANTES de guardar: si llega un segundo Enter o clic, seguir() lo ignora.
        self.confirmada = True
        try:
            reserva_id = self.app.reservas.crear(self.app.usuario.id, self.cliente.id,
                                                 self.paquete.id, self.personas)
        except ValueError as error:
            # Por ejemplo: otro agente tomó los últimos cupos mientras tanto.
            avisar(self.app, f"{error} Elige el paquete de nuevo.", "error")
            self.confirmada = False
            self.disponibles = self.app.paquetes.disponibles()
            self.paquete = None
            self.ir_paso(0)
            return
        self._mostrar_pase(reserva_id)

    def _mostrar_pase(self, reserva_id):
        self.ruta.mover(len(PASOS_RESERVA))
        self.pie.destroy()  # los botones Atrás/Confirmar ya no existen
        for hijo in self.zona.winfo_children():
            hijo.destroy()
        texto(self.zona, "✓  ¡Reserva confirmada!", 16, "bold", color=E.EXITO).pack(anchor="w")
        texto(self.zona, "Los cupos ya se descontaron. Ahora puedes cobrarla o seguir "
              "trabajando.", 10, color=E.TEXTO_SUAVE).pack(anchor="w", pady=(2, 14))
        PaseReserva(self.zona, reserva_id, f"{self.cliente.nombre} {self.cliente.apellido}",
                    self.paquete.nombre, self.paquete.fecha_inicio, self.paquete.fecha_termino,
                    self.personas, self.personas * self.paquete.precio).pack(anchor="w")
        botones = tk.Frame(self.zona, bg=E.PANEL)
        botones.pack(anchor="w", pady=(16, 0))
        reserva = next((r for r in self.app.reservas.confirmadas() if r.id == reserva_id), None)
        if reserva:
            Boton(botones, "$  Registrar la venta ahora", lambda: DialogoVenta(
                self.app, reserva, al_terminar=lambda: self.app.ir_a("reservas"))).pack(
                side="left")
        Boton(botones, "Hacer otra reserva", lambda: self.app.ir_a("reservar"),
              "secundario").pack(side="left", padx=8)
        self.resumen.pack_forget()

    # --- resumen de la derecha ---
    def _pintar_resumen(self):
        for hijo in self.resumen.winfo_children():
            hijo.destroy()
        texto(self.resumen, "Resumen", 13, "bold").pack(anchor="w")
        if self.paquete:
            chip_cupos(self.resumen, self.paquete).pack(anchor="w", pady=(6, 0))
        filas = [
            ("Paquete", self.paquete.nombre if self.paquete else "Sin elegir"),
            ("Fechas", fechas_paquete(self.paquete) if self.paquete else "—"),
            ("Cliente", f"{self.cliente.nombre} {self.cliente.apellido}"
             if self.cliente else "Sin elegir"),
            ("Pasajeros", str(self.personas) if self.paquete else "—"),
        ]
        for titulo, valor in filas:
            texto(self.resumen, titulo, 9, color=E.TEXTO_SUAVE).pack(anchor="w", pady=(10, 0))
            texto(self.resumen, valor, 10, "bold", wraplength=260).pack(anchor="w")
        tk.Frame(self.resumen, bg=E.BORDE, height=1).pack(fill="x", pady=14)
        if self.paquete:
            texto(self.resumen, f"{self.personas} × {E.pesos(self.paquete.precio)}", 10,
                  color=E.TEXTO_SUAVE).pack(anchor="w")
        texto(self.resumen, "Total", 10, color=E.TEXTO_SUAVE).pack(anchor="w", pady=(6, 0))
        total = E.pesos(self.personas * self.paquete.precio) if self.paquete else "—"
        texto(self.resumen, total, 22, "bold", color=E.ACENTO).pack(anchor="w")


def ficha_cliente(padre, cliente):
    ficha = tk.Frame(padre, bg=E.PANEL_2, padx=14, pady=12, highlightthickness=1,
                     highlightbackground=E.EXITO)
    ficha.pack(anchor="w", fill="x")
    texto(ficha, f"✓  {cliente.nombre} {cliente.apellido}", 12, "bold", color=E.EXITO).pack(
        anchor="w")
    texto(ficha, f"RUT {cliente.rut}   ·   {cliente.correo}   ·   {cliente.telefono}", 9,
          color=E.TEXTO_SUAVE).pack(anchor="w", pady=(2, 0))
    if cliente.observaciones:
        texto(ficha, f"Observaciones: {cliente.observaciones}", 9, color=E.TEXTO_SUAVE,
              wraplength=520).pack(anchor="w")
    return ficha


# ======================================================================
# Reservas y ventas
# ======================================================================

class VistaReservas(tk.Frame):
    def __init__(self, padre, app):
        super().__init__(padre, bg=E.FONDO)
        self.app = app
        self.admin = app.usuario.es_administrador()
        self.filtro = "todas" if self.admin else "confirmada"
        encabezado(self, "Reservas y ventas",
                   "Selecciona una reserva confirmada para cobrarla o anularla."
                   + ("" if self.admin else " Como agente ves las reservas por vender."))

        barra = tk.Frame(self, bg=E.FONDO)
        barra.pack(fill="x", pady=(14, 4))
        self.busqueda = Campo(barra, "Buscar por cliente o paquete", opcional=True,
                              marcar_valido=False, largo_maximo=60, al_cambiar=self.pintar,
                              ancho=34)
        self.busqueda.pack(side="left")
        if self.admin:
            Segmentado(barra, [("todas", "Todas"), ("confirmada", "Por vender"),
                               ("vendida", "Vendidas"), ("anulada", "Anuladas")],
                       self._cambiar_filtro, "todas").pack(side="right", anchor="s", pady=(0, 18))

        acciones = tk.Frame(self, bg=E.FONDO)
        acciones.pack(side="bottom", fill="x", pady=(12, 0))
        self.boton_vender = Boton(acciones, "$  Registrar venta", self.vender)
        self.boton_vender.pack(side="right")
        self.boton_anular = Boton(acciones, "Anular reserva", self.anular, "secundario")
        self.boton_anular.pack(side="right", padx=8)
        self.detalle = texto(acciones, "", 10, color=E.TEXTO_SUAVE)
        self.detalle.pack(side="left")

        self.tabla = crear_tabla(self, [
            ("numero", "N°", 50, "center"), ("fecha", "Fecha", 150, "w"),
            ("cliente", "Cliente", 180, "w"), ("paquete", "Paquete", 200, "w"),
            ("personas", "Personas", 80, "center"), ("estado", "Estado", 100, "center"),
            ("total", "Total vendido", 120, "e"),
        ])
        self.tabla.tag_configure("vendida", foreground=E.EXITO)
        self.tabla.tag_configure("anulada", foreground=E.TEXTO_SUAVE)
        self.tabla.tag_configure("confirmada", foreground=E.TEXTO)
        self.tabla.bind("<<TreeviewSelect>>", lambda _e: self._seleccion())
        self.tabla.bind("<Double-1>", lambda _e: self.vender())
        self.cargar()

    def _cambiar_filtro(self, filtro):
        self.filtro = filtro
        self.pintar()

    def cargar(self):
        if not self.winfo_exists():
            return
        lista = self.app.reservas.historial() if self.admin else self.app.reservas.confirmadas()
        self.por_id = {str(r.id): r for r in lista}
        self.pintar()

    def pintar(self):
        buscado = E.sin_tildes(self.busqueda.var.get().strip())
        self.tabla.delete(*self.tabla.get_children())
        for reserva in self.por_id.values():
            if self.filtro != "todas" and reserva.estado != self.filtro:
                continue
            if buscado not in E.sin_tildes(f"{reserva.cliente} {reserva.paquete}"):
                continue
            total = E.pesos(reserva.total_vendido) if reserva.total_vendido is not None else "—"
            self.tabla.insert("", "end", iid=str(reserva.id), tags=(reserva.estado,), values=(
                reserva.id, E.fecha_corta(reserva.fecha_reserva), reserva.cliente,
                reserva.paquete, reserva.cantidad_personas, NOMBRES_ESTADO[reserva.estado], total,
            ))
        self._seleccion()

    def _elegida(self):
        seleccion = self.tabla.selection()
        return self.por_id.get(seleccion[0]) if seleccion else None

    def _seleccion(self):
        reserva = self._elegida()
        se_puede = reserva is not None and reserva.estado == "confirmada"
        self.boton_vender.activar(se_puede)
        self.boton_anular.activar(se_puede)
        if reserva is None:
            filas = len(self.tabla.get_children())
            self.detalle.config(text=f"{filas} reserva(s). Selecciona una para ver qué puedes "
                                     "hacer." if filas else "No hay reservas que mostrar.")
        elif se_puede:
            self.detalle.config(text=f"Reserva N° {reserva.id}: {reserva.cliente}")
        else:
            self.detalle.config(text=f"La reserva N° {reserva.id} ya está "
                                     f"{reserva.estado}: no se puede cambiar.")

    def vender(self):
        reserva = self._elegida()
        if reserva is not None and reserva.estado == "confirmada":
            DialogoVenta(self.app, reserva, al_terminar=self.cargar)

    def anular(self):
        reserva = self._elegida()
        if reserva is None or reserva.estado != "confirmada":
            return
        if not preguntar(self.app, "¿Anular la reserva?",
                         f"La reserva N° {reserva.id} de {reserva.cliente} "
                         f"({reserva.cantidad_personas} persona(s)) quedará anulada y los cupos "
                         f"volverán a «{reserva.paquete}». Esto no se puede deshacer.",
                         "Sí, anular", peligro=True):
            return
        try:
            self.app.reservas.anular(reserva.id)
        except ValueError as error:
            # Por ejemplo: alguien la vendió en otra ventana mientras tanto.
            avisar(self.app, f"{error} La lista se actualizó.", "error")
        else:
            avisar(self.app, f"Reserva N° {reserva.id} anulada. Los cupos volvieron al paquete.")
        self.cargar()


class DialogoVenta(Dialogo):
    """Cobrar una reserva: extras opcionales, método de pago y total que se ve al tiro."""

    def __init__(self, app, reserva, al_terminar=None):
        super().__init__(app, "Registrar venta")
        self.app = app
        self.reserva = reserva
        self.al_terminar = al_terminar
        self.paquete = app.paquetes.buscar_por_id(reserva.paquete_id)
        self.cobrando = False
        cuerpo = self.cuerpo

        texto(cuerpo, "Registrar venta", 16, "bold").pack(anchor="w")
        texto(cuerpo, f"Reserva N° {reserva.id}  ·  {reserva.cliente}", 10,
              color=E.TEXTO_SUAVE).pack(anchor="w")
        info = tk.Frame(cuerpo, bg=E.PANEL_2, padx=14, pady=10)
        info.pack(fill="x", pady=12)
        texto(info, self.paquete.nombre, 11, "bold").pack(anchor="w")
        texto(info, f"{reserva.cantidad_personas} persona(s) × {E.pesos(self.paquete.precio)}",
              10, color=E.TEXTO_SUAVE).pack(anchor="w")

        texto(cuerpo, "Extras opcionales (por persona)", 10, "bold").pack(anchor="w")
        self.marcas = []
        extras = app.costos.listar(reserva.paquete_id)
        if not extras:
            texto(cuerpo, "Este paquete no tiene extras.", 9, color=E.TEXTO_SUAVE).pack(anchor="w")
        for costo in extras:
            marcado = tk.IntVar(value=0)
            tk.Checkbutton(cuerpo, text=f"{costo.nombre}   +{E.pesos(costo.monto)}",
                           variable=marcado, command=self._total, bg=E.PANEL, fg=E.TEXTO,
                           selectcolor=E.PANEL_2, activebackground=E.PANEL,
                           activeforeground=E.TEXTO, font=E.letra(10), cursor="hand2",
                           anchor="w").pack(anchor="w")
            self.marcas.append((costo, marcado))

        texto(cuerpo, "¿Cómo paga el cliente?", 10, "bold").pack(anchor="w", pady=(14, 6))
        self.metodo = Segmentado(cuerpo, [(m, NOMBRES_PAGO.get(m, m.capitalize()))
                                          for m in METODOS_PAGO], lambda _m: self._total())
        self.metodo.pack(anchor="w")

        tk.Frame(cuerpo, bg=E.BORDE, height=1).pack(fill="x", pady=16)
        fila = tk.Frame(cuerpo, bg=E.PANEL)
        fila.pack(fill="x")
        texto(fila, "Total a cobrar", 11, color=E.TEXTO_SUAVE).pack(side="left")
        self.etiqueta_total = texto(fila, "", 20, "bold", color=E.ACENTO)
        self.etiqueta_total.pack(side="right")
        self.error = texto(cuerpo, "", 9, color=E.ERROR, wraplength=420)
        self.error.pack(anchor="w", pady=(6, 0))

        botones = tk.Frame(cuerpo, bg=E.PANEL)
        botones.pack(fill="x", pady=(10, 0))
        self.boton_cobrar = Boton(botones, "Cobrar", self.cobrar)
        self.boton_cobrar.pack(side="right")
        Boton(botones, "Cancelar", self.destroy, "secundario").pack(side="right", padx=(0, 8))
        self._total()
        self.mostrar()

    def _elegidos(self):
        return [costo for costo, marcado in self.marcas if marcado.get()]

    def _total(self):
        por_persona = self.paquete.precio + sum(c.monto for c in self._elegidos())
        total = self.reserva.cantidad_personas * por_persona
        self.etiqueta_total.config(text=E.pesos(total))
        if self.metodo.valor is None:
            self.boton_cobrar.config(text="Cobrar")
            self.boton_cobrar.activar(False)
            self.error.config(text="Elige cómo paga el cliente para poder cobrar.",
                              fg=E.TEXTO_SUAVE)
        else:
            self.boton_cobrar.config(text=f"Cobrar {E.pesos(total)}")
            self.boton_cobrar.activar(True)
            self.error.config(text="")

    def cobrar(self):
        if self.metodo.valor is None or self.cobrando:
            return
        self.cobrando = True  # un segundo clic no hace nada
        try:
            venta = self.app.ventas.registrar(self.app.usuario.id, self.reserva.id,
                                              self.metodo.valor, [c.id for c in self._elegidos()])
        except ValueError as error:
            self.cobrando = False
            self.error.config(text=str(error), fg=E.ERROR)
            return
        self.destroy()
        avisar(self.app, f"Venta registrada por {E.pesos(venta.calcular_total())}.")
        if self.al_terminar:
            self.al_terminar()
        DialogoRecibo(self.app, venta)


class DialogoRecibo(Dialogo):
    def __init__(self, app, venta):
        super().__init__(app, "Recibo")
        cuerpo = self.cuerpo
        texto(cuerpo, "✓  Venta registrada", 15, "bold", color=E.EXITO).pack(anchor="w")
        ticket = tk.Frame(cuerpo, bg=E.PANEL_2, padx=20, pady=16)
        ticket.pack(fill="x", pady=14)

        def linea(contenido, tamano=10, grosor="normal", color=None):
            tk.Label(ticket, text=contenido, font=(E.LETRA_TICKET, tamano, grosor),
                     fg=color or E.TEXTO, bg=E.PANEL_2, anchor="w", justify="left").pack(
                fill="x")

        linea(f"RECIBO N° {venta.id:04d}", 13, "bold")
        linea(f"Fecha:   {E.fecha_corta(venta.fecha_venta)}", color=E.TEXTO_SUAVE)
        linea(f"Cliente: {venta.cliente}", color=E.TEXTO_SUAVE)
        linea("- " * 22, color=E.BORDE)
        for detalle in venta.detalles:
            linea(E.cortar(detalle.descripcion, 40), grosor="bold")
            linea(f"  {detalle.cantidad} × {E.pesos(detalle.precio_unitario)}"
                  f" = {E.pesos(detalle.calcular_total())}", color=E.TEXTO_SUAVE)
        linea("- " * 22, color=E.BORDE)
        linea(f"TOTAL {E.pesos(venta.calcular_total())}", 14, "bold", E.ACENTO)
        linea(f"Pagado con {NOMBRES_PAGO.get(venta.metodo_pago, venta.metodo_pago)}",
              color=E.TEXTO_SUAVE)

        botones = tk.Frame(cuerpo, bg=E.PANEL)
        botones.pack(fill="x")
        listo = Boton(botones, "Listo", self.destroy)
        listo.pack(side="right")

        def copiar():
            self.clipboard_clear()
            self.clipboard_append(venta.generar_recibo())
            boton_copiar.config(text="✓ Copiado")
        boton_copiar = Boton(botones, "Copiar recibo", copiar, "secundario")
        boton_copiar.pack(side="right", padx=(0, 8))
        self.mostrar()
        listo.focus_set()


# ======================================================================
# Clientes
# ======================================================================

class FormCliente(tk.Frame):
    """Formulario de cliente. Se usa en la pantalla Clientes y dentro de Nueva reserva."""

    def __init__(self, padre, app, al_guardar, rut_fijo=None, con_boton=True):
        """rut_fijo: el RUT ya se escribió antes (en Nueva reserva) y no se vuelve a pedir.
        con_boton=False: quien usa el formulario pone su propio botón y llama a guardar()."""
        super().__init__(padre, bg=padre["bg"])
        self.app = app
        self.al_guardar = al_guardar
        self.rut_fijo = rut_fijo

        def rut_nuevo(contenido):
            rut = validar_rut(contenido)
            if app.clientes.buscar_por_rut(rut) is not None:
                raise ValueError("Ya existe un cliente con ese RUT.")
            return rut

        self.campos = {
            "rut": Campo(self, "RUT", rut_nuevo, ayuda="Ejemplo: 12345678-5", largo_maximo=12),
            "nombre": Campo(self, "Nombre", lambda t: validar_nombre_persona(t, "el nombre"),
                            largo_maximo=60),
            "apellido": Campo(self, "Apellido",
                              lambda t: validar_nombre_persona(t, "el apellido"),
                              largo_maximo=60),
            "correo": Campo(self, "Correo", validar_correo, ayuda="Ejemplo: nombre@correo.cl",
                            largo_maximo=LARGO_CORREO),
            "telefono": Campo(self, "Teléfono", validar_telefono,
                              ayuda="Ejemplo: +56912345678", largo_maximo=15),
            "observaciones": Campo(self, "Observaciones (opcional)",
                                   lambda t: validar_texto(t, "las observaciones",
                                                           LARGO_DESCRIPCION, False),
                                   opcional=True,
                                   marcar_valido=False, largo_maximo=200),
        }
        posiciones = {"rut": (0, 0), "nombre": (1, 0), "apellido": (1, 1), "correo": (2, 0),
                      "telefono": (2, 1), "observaciones": (3, 0)}
        if rut_fijo:
            del self.campos["rut"], posiciones["rut"]
        for clave, (fila, columna) in posiciones.items():
            self.campos[clave].grid(row=fila, column=columna, sticky="ew", pady=(0, 6),
                                    padx=(0, 14) if columna == 0 else 0,
                                    columnspan=2 if clave == "observaciones" else 1)
        self.columnconfigure(0, weight=1, uniform="cliente")
        self.columnconfigure(1, weight=1, uniform="cliente")
        if con_boton:
            Boton(self, "Guardar cliente", self.guardar).grid(row=4, column=0, sticky="w",
                                                              pady=(6, 0))

    def guardar(self):
        if not revisar_campos(self.app, list(self.campos.values())):
            return
        datos = {clave: campo.valor() for clave, campo in self.campos.items()}
        if self.rut_fijo:
            datos["rut"] = self.rut_fijo
        try:
            cliente = self.app.clientes.crear(
                datos["rut"], datos["nombre"], datos["apellido"], datos["correo"],
                datos["telefono"], datos["observaciones"])
        except ValueError as error:
            avisar(self.app, str(error), "error")
            return
        for campo in self.campos.values():
            campo.limpiar()
        self.al_guardar(cliente)


class VistaClientes(tk.Frame):
    def __init__(self, padre, app):
        super().__init__(padre, bg=E.FONDO)
        self.app = app
        encabezado(self, "Clientes", "Registra clientes nuevos o busca uno por su RUT.")
        cuerpo = tk.Frame(self, bg=E.FONDO)
        cuerpo.pack(fill="both", expand=True, pady=(16, 0))
        cuerpo.columnconfigure(0, weight=3, uniform="clientes")
        cuerpo.columnconfigure(1, weight=2, uniform="clientes")

        registrar = Tarjeta(cuerpo)
        registrar.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        texto(registrar, "Registrar cliente", 13, "bold").pack(anchor="w", pady=(0, 10))
        FormCliente(registrar, app, self._guardado).pack(fill="x")

        buscar = Tarjeta(cuerpo)
        buscar.grid(row=0, column=1, sticky="nsew")
        texto(buscar, "Buscar cliente", 13, "bold").pack(anchor="w", pady=(0, 10))
        self.campo_rut = Campo(buscar, "RUT", validar_rut, ayuda="Ejemplo: 12345678-5",
                               largo_maximo=12, al_cambiar=self._buscar)
        self.campo_rut.pack(fill="x")
        self.resultado = tk.Frame(buscar, bg=E.PANEL)
        self.resultado.pack(fill="x", pady=(10, 0))

    def _guardado(self, cliente):
        avisar(self.app, f"Cliente registrado: {cliente.describir()}",
               accion=("Hacerle una reserva",
                       lambda: self.app.ir_a("reservar", rut=cliente.rut)))

    def _buscar(self):
        for hijo in self.resultado.winfo_children():
            hijo.destroy()
        rut, error = self.campo_rut.resultado()
        if error is not None:
            return
        cliente = self.app.clientes.buscar_por_rut(rut)
        if cliente is None:
            texto(self.resultado, "No hay ningún cliente con ese RUT.", 10,
                  color=E.AVISO).pack(anchor="w")
            return
        ficha_cliente(self.resultado, cliente)
        Boton(self.resultado, "✈  Reservar para este cliente",
              lambda: self.app.ir_a("reservar", rut=cliente.rut)).pack(anchor="w", pady=(10, 0))
