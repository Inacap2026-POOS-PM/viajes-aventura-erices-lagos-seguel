"""Pruebas de la interfaz gráfica. Ejecutar: python -m unittest

Abren la ventana escondida (withdraw) con una base temporal. Si el computador no
tiene pantalla (por ejemplo un servidor), estas pruebas se saltan.
"""
import os
import secrets
import tempfile
import time
import tkinter as tk
import unittest
from datetime import date, timedelta

from gui import estilo as E
from gui.componentes import Campo, validar_numero
from gui.ventana import SECCIONES, Aplicacion
from infraestructura.cliente_repositorio import ClienteRepositorio
from infraestructura.conexion import conectar, crear_tablas
from infraestructura.destino_repositorio import DestinoRepositorio
from infraestructura.paquete_repositorio import PaqueteRepositorio
from infraestructura.usuario_repositorio import UsuarioRepositorio
from main import INTENTOS_MAXIMOS


class PruebaFormatos(unittest.TestCase):
    def test_pesos_con_puntos_de_miles(self):
        self.assertEqual(E.pesos(1234567), "$1.234.567")
        self.assertEqual(E.pesos(0), "$0")

    def test_fecha_corta_y_dias(self):
        self.assertEqual(E.fecha_corta("2027-03-12"), "12/03/2027")
        self.assertEqual(E.fecha_corta("2026-12-17 10:30"), "17/12/2026 10:30")
        self.assertEqual(E.dias_de_viaje("2027-03-12", "2027-03-24"), 13)

    def test_buscar_sin_tildes(self):
        self.assertEqual(E.sin_tildes("Chiloé ÁRICA"), "chiloe arica")


class PruebaVentana(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.mkdtemp()
        self.conexion = conectar(os.path.join(carpeta, "prueba.db"))
        crear_tablas(self.conexion)
        self.clave = secrets.token_urlsafe(12) + "a1"  # al azar: no queda escrita en el código
        usuarios = UsuarioRepositorio(self.conexion)
        self.admin = usuarios.crear("admin1", self.clave, "administrador")
        usuarios.crear("agente1", self.clave, "agente")
        destino = DestinoRepositorio(self.conexion).crear(self.admin.id, "Chiloé", "Palafitos",
                                                          260000)
        self.paquete = PaqueteRepositorio(self.conexion).crear(
            self.admin.id, "Sur", str(date.today() + timedelta(30)),
            str(date.today() + timedelta(35)), 3, 300000, [destino.id])
        ClienteRepositorio(self.conexion).crear("11111111-1", "Ana", "Soto", "ana@correo.cl",
                                                "+56912345678")
        try:
            self.app = Aplicacion(self.conexion)
        except tk.TclError:
            self.skipTest("Este computador no tiene pantalla para abrir ventanas.")
        self.app.withdraw()

    def tearDown(self):
        self.app.destroy()
        self.conexion.close()

    def entrar(self, usuario, clave):
        self.app.campo_usuario.poner(usuario)
        self.app.campo_clave.poner(clave)
        self.app.entrar()

    def test_login_correcto_e_incorrecto(self):
        self.entrar("admin1", "otra-clave")
        self.assertIsNone(self.app.usuario)
        self.entrar("no-existe", "otra-clave")
        # Mismo mensaje si el usuario no existe o si la clave está mala.
        self.assertIn("Usuario o contraseña incorrectos", self.app.error_login["text"])
        self.entrar("admin1", self.clave)
        self.assertEqual(self.app.usuario.nombre_usuario, "admin1")

    def test_bloqueo_despues_de_varios_intentos(self):
        for _ in range(INTENTOS_MAXIMOS):
            self.entrar("admin1", "otra-clave")
        self.assertGreater(self.app.bloqueado_hasta, time.monotonic())
        # Bloqueado: ni siquiera con la clave correcta entra.
        self.entrar("admin1", self.clave)
        self.assertIsNone(self.app.usuario)

    def test_administrador_abre_todas_las_pantallas(self):
        self.entrar("admin1", self.clave)
        for seccion in SECCIONES:
            self.app.ir_a(seccion.clave)
            self.assertEqual(self.app.seccion_actual, seccion.clave)

    def test_agente_no_entra_a_pantallas_de_administrador(self):
        self.entrar("agente1", self.clave)
        self.app.ir_a("destinos")
        self.assertEqual(self.app.seccion_actual, "inicio")
        self.assertNotIn("destinos", self.app.botones_menu)

    def test_reserva_paso_a_paso_descuenta_cupos(self):
        self.entrar("agente1", self.clave)
        self.app.ir_a("reservar", paquete_id=self.paquete.id)
        vista = self.app.contenido.winfo_children()[0]
        vista.campo_rut.poner("11.111.111-1")
        self.assertIsNotNone(vista.cliente)
        vista.seguir()                  # a pasajeros
        vista._cambiar_personas(5)      # pide 5, pero solo hay 3 cupos
        self.assertEqual(vista.personas, 3)
        vista.seguir()                  # a confirmar
        vista.seguir()                  # confirma
        self.assertEqual(self.app.paquetes.buscar_por_id(self.paquete.id).cupos, 0)

    def test_registrar_cliente_nuevo_dentro_de_la_reserva(self):
        self.entrar("agente1", self.clave)
        self.app.ir_a("reservar", paquete_id=self.paquete.id)
        vista = self.app.contenido.winfo_children()[0]
        vista.campo_rut.poner("12345678-5")        # RUT que no está registrado
        vista._formulario_cliente("12345678-5")     # botón "Registrarlo ahora"
        self.assertIn("Guardar cliente", vista.boton_seguir["text"])
        campos = vista.form_cliente.campos
        self.assertNotIn("rut", campos)            # el RUT no se pide dos veces
        campos["nombre"].poner("Henry")
        campos["apellido"].poner("Soto")
        campos["correo"].poner("henry@correo.cl")
        campos["telefono"].poner("+56945554013")
        vista.seguir()                              # "Guardar cliente y seguir"
        self.assertEqual(vista.paso, 2)
        self.assertEqual(vista.cliente.rut, "12345678-5")

    def test_confirmar_dos_veces_guarda_una_sola_reserva(self):
        self.entrar("agente1", self.clave)
        self.app.ir_a("reservar", paquete_id=self.paquete.id)
        vista = self.app.contenido.winfo_children()[0]
        vista.campo_rut.poner("11111111-1")
        vista.seguir()
        vista.seguir()
        vista.seguir()  # confirma
        vista.seguir()  # Enter repetido o doble clic
        total = self.conexion.execute("SELECT COUNT(*) FROM reserva").fetchone()[0]
        self.assertEqual(total, 1)

    def test_campo_valida_y_no_acepta_letras_en_numeros(self):
        campo = Campo(self.app, "Precio", validar_numero(), solo_numeros=True)
        for raro in ("12a", "-5", "1.000", "²", "١٢٣", "１２３"):
            campo.entrada.insert(0, raro)  # el teclado no deja escribirlos
            self.assertEqual(campo.var.get(), "", raro)
        campo.entrada.insert(0, "350000")
        self.assertEqual(campo.valor(), 350000)
        vacio = Campo(self.app, "Nombre")
        self.assertFalse(vacio.valido)


if __name__ == "__main__":
    unittest.main()
