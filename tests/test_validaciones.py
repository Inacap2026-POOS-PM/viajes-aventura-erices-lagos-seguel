"""Pruebas de las validaciones de datos (RUT, nombres, correos, usuarios, claves, montos)
y de que los datos guardados ANTES de estas reglas se sigan pudiendo usar.
Ejecutar: python -m unittest"""
import io
import secrets
import sqlite3
import unittest
from contextlib import redirect_stdout
from datetime import date, timedelta
from unittest import mock

import entrada
from dominio.cliente import validar_correo, validar_rut
from infraestructura.claves import crear_hash
from infraestructura.cliente_repositorio import ClienteRepositorio
from infraestructura.conexion import conectar, crear_tablas
from infraestructura.costo_repositorio import CostoRepositorio
from infraestructura.destino_repositorio import DestinoRepositorio
from infraestructura.paquete_repositorio import PaqueteRepositorio
from infraestructura.reserva_repositorio import ReservaRepositorio
from infraestructura.usuario_repositorio import UsuarioRepositorio, problema_de_clave


def en_dias(dias):
    return str(date.today() + timedelta(days=dias))


class PruebaValidaciones(unittest.TestCase):
    def setUp(self):
        self.conexion = conectar(":memory:")
        crear_tablas(self.conexion)
        self.usuarios = UsuarioRepositorio(self.conexion)
        self.admin = self.usuarios.crear("admin", secrets.token_urlsafe(12) + "a1",
                                         "administrador")
        self.clientes = ClienteRepositorio(self.conexion)
        self.destinos = DestinoRepositorio(self.conexion)
        self.paquetes = PaqueteRepositorio(self.conexion)
        self.destino = self.destinos.crear(self.admin.id, "Chiloé", "Palafitos", 1000)

    def tearDown(self):
        self.conexion.close()

    def guardar_directo(self, sql, datos):
        """Simula un dato guardado antes de las reglas nuevas (sin pasar por el repositorio)."""
        with self.conexion:
            return self.conexion.execute(sql, datos).lastrowid

    def nuevo_cliente(self, rut="12345678-5", nombre="Ana", apellido="Rojas",
                      correo="ana@correo.cl"):
        return self.clientes.crear(rut, nombre, apellido, correo, "+56912345678")

    # RUT
    def test_rut_con_cero_adelante_es_el_mismo_cliente(self):
        self.assertEqual(validar_rut("01.234.567-4"), "1234567-4")
        self.nuevo_cliente("1234567-4")
        with self.assertRaises(ValueError):
            self.nuevo_cliente("01234567-4")
        self.assertEqual(self.clientes.buscar_por_rut("01234567-4").rut, "1234567-4")

    def test_rut_absurdo_no_se_acepta(self):
        for rut in ("0000000-0", "00000000-0", "123-4", "١٢٣٤٥٦٧٨-5"):
            with self.subTest(rut=rut), self.assertRaises(ValueError):
                validar_rut(rut)

    # Nombres y textos
    def test_nombres_sin_sentido_no_se_guardan(self):
        for nombre in ("123", "!!!", "A\x00na", "Ana​", "A" * 101, "-Ana"):
            with self.subTest(nombre=nombre), self.assertRaises(ValueError):
                self.nuevo_cliente(nombre=nombre)

    def test_nombres_reales_se_guardan_limpios(self):
        cliente = self.nuevo_cliente(nombre="  María   José ", apellido="O'Higgins-Pérez")
        self.assertEqual(cliente.nombre, "María José")
        self.assertEqual(cliente.apellido, "O'Higgins-Pérez")

    def test_correo_malformado_o_muy_largo(self):
        for correo in ("a@..c", "a@b", "a..b@c.cl", "a b@c.cl", "a" * 80 + "@b.cl"):
            with self.subTest(correo=correo), self.assertRaises(ValueError):
                validar_correo(correo)
        self.assertEqual(validar_correo(" ana.rojas+viajes@correo.cl "),
                         "ana.rojas+viajes@correo.cl")

    # Usuarios y claves
    def test_usuario_casi_igual_o_con_espacios(self):
        for nombre in ("ADMIN", " Admin ", "ana maria", "ab", "josé"):
            with self.subTest(nombre=nombre), self.assertRaises(ValueError):
                self.usuarios.crear(nombre, "clave123", "agente")

    def test_claves_debiles(self):
        for clave in ("12345678", " " * 8, "abcdefgh", "abc1"):
            with self.subTest(clave=clave):
                self.assertIsNotNone(problema_de_clave(clave))
        self.assertIsNone(problema_de_clave("viajes2026"))

    # Destinos, paquetes y costos
    def test_destino_repetido_sin_tildes_ni_mayusculas(self):
        with self.assertRaises(ValueError):
            self.destinos.crear(self.admin.id, "  chiloe ", "Otra", 500)

    def test_paquete_a_cero_pesos_o_con_fecha_pasada(self):
        datos = ("Sur", en_dias(10), en_dias(15), 5)
        with self.assertRaises(ValueError):
            self.paquetes.crear(self.admin.id, *datos, 0, [self.destino.id])
        with self.assertRaises(ValueError):
            self.paquetes.crear(self.admin.id, "Viejo", "2001-01-01", "2001-01-05", 5, 900,
                                [self.destino.id])

    def test_paquete_con_destino_eliminado(self):
        oculto = self.destinos.crear(self.admin.id, "Arica", "Playa", 500)
        self.destinos.ocultar(oculto.id)
        with self.assertRaises(ValueError):
            self.paquetes.crear(self.admin.id, "Norte", en_dias(10), en_dias(15), 5, 900,
                                [oculto.id])

    def test_ids_o_tipos_malos_avisan_sin_error_tecnico(self):
        paquete = self.paquetes.crear(self.admin.id, "Sur", en_dias(10), en_dias(15), 5, 900,
                                      [self.destino.id])
        with self.assertRaises(ValueError):
            ReservaRepositorio(self.conexion).crear(self.admin.id, 999, paquete.id, 1)
        with self.assertRaises(ValueError):
            CostoRepositorio(self.conexion).crear(999, "Seguro", 100)
        with self.assertRaises(ValueError):
            self.destinos.crear(self.admin.id, "Arica", "Playa", "100")
        with self.assertRaises(ValueError):
            ReservaRepositorio(self.conexion).crear(self.admin.id, 1, paquete.id, True)

    # Los datos que ya estaban guardados no se rompen
    def test_datos_antiguos_se_siguen_leyendo(self):
        self.guardar_directo(
            "INSERT INTO cliente (cli_rut, cli_nombre, cli_apellido, cli_correo, cli_telefono) "
            "VALUES (?, ?, ?, ?, ?)", ("01234567-4", "123", "!!!", "a@..c", "912345678"))
        antiguo = self.clientes.buscar_por_rut("1234567-4")
        self.assertEqual((antiguo.rut, antiguo.nombre), ("01234567-4", "123"))
        with self.assertRaises(ValueError):  # y no se puede duplicar sin el cero
            self.nuevo_cliente("1234567-4")

    def test_usuario_antiguo_sigue_entrando(self):
        clave_antigua = "12345678"  # hoy no cumpliría la regla de letras y números
        self.guardar_directo(
            "INSERT INTO usuario (usu_usuario, usu_contrasena, usu_rol) VALUES (?, ?, ?)",
            ("ana maria", crear_hash(clave_antigua), "agente"))
        self.assertIsNotNone(self.usuarios.autenticar("ana maria", clave_antigua))

    def test_destino_repetido_antiguo_se_puede_modificar(self):
        repetido = self.guardar_directo(
            "INSERT INTO destino (usu_id, des_nombre, des_descripcion, des_precio) "
            "VALUES (?, ?, ?, ?)", (self.admin.id, "chiloe", "Copia antigua", 500))
        self.destinos.modificar(repetido, "chiloe", "Copia corregida", 700)
        self.assertEqual(self.destinos.buscar_por_id(repetido).precio, 700)

    def test_paquete_que_ya_empezo_conserva_su_fecha(self):
        paquete = self.paquetes.crear(self.admin.id, "Sur", en_dias(10), en_dias(15), 5, 900,
                                      [self.destino.id])
        with self.conexion:
            self.conexion.execute("UPDATE paquete_viaje SET paq_fecha_inicio = ? "
                                  "WHERE paq_id = ?", (en_dias(-2), paquete.id))
        self.paquetes.modificar(paquete.id, "Sur", en_dias(-2), en_dias(15), 3, 900,
                                [self.destino.id])
        self.assertEqual(self.paquetes.buscar_por_id(paquete.id).cupos, 3)

    # Consola
    def test_consola_avisa_si_la_base_esta_ocupada(self):
        def falla():
            raise sqlite3.OperationalError("database is locked")
        salida = io.StringIO()
        with mock.patch("builtins.input", side_effect=["1", "0"]), redirect_stdout(salida):
            entrada.ejecutar_menu("PRUEBA", [("Guardar", falla)], "Salir")
        self.assertIn("No se pudo usar la base de datos", salida.getvalue())


if __name__ == "__main__":
    unittest.main()
