"""Pruebas del paso 9 (inicio de sesión). Ejecutar: python -m unittest"""
import secrets
import sqlite3
import unittest

from infraestructura.conexion import conectar, crear_tablas
from infraestructura.usuario_repositorio import UsuarioRepositorio


class PruebaLogin(unittest.TestCase):
    def setUp(self):
        self.conexion = conectar(":memory:")
        crear_tablas(self.conexion)
        self.usuarios = UsuarioRepositorio(self.conexion)
        # Clave generada al azar: no queda ninguna contraseña escrita en el código.
        self.clave = secrets.token_urlsafe(12) + "a1"
        self.usuarios.crear("ana", self.clave, "agente")

    def tearDown(self):
        self.conexion.close()

    def test_datos_correctos_entran(self):
        usuario = self.usuarios.autenticar("ana", self.clave)
        self.assertIsNotNone(usuario)
        self.assertEqual(usuario.rol, "agente")

    def test_usuario_inexistente_y_clave_mala_dan_lo_mismo(self):
        self.assertIsNone(self.usuarios.autenticar("nadie", self.clave))
        self.assertIsNone(self.usuarios.autenticar("ana", "otra-clave-cualquiera"))

    def test_la_clave_no_se_puede_leer_en_la_bd(self):
        fila = self.conexion.execute("SELECT usu_contrasena FROM usuario").fetchone()
        self.assertNotIn(self.clave, fila[0])
        self.assertTrue(fila[0].startswith("$2"))  # formato bcrypt

    def test_inyeccion_sql_no_entra(self):
        self.assertIsNone(self.usuarios.autenticar("' OR '1'='1", "' OR '1'='1"))

    def test_validaciones(self):
        with self.assertRaises(ValueError):
            self.usuarios.crear("ana", secrets.token_urlsafe(12) + "a1", "agente")  # repetido
        with self.assertRaises(ValueError):
            self.usuarios.crear("luis", "corta", "agente")
        with self.assertRaises(ValueError):
            self.usuarios.crear("luis", secrets.token_urlsafe(12) + "a1", "jefe")

    def test_clave_muy_larga_no_cae_y_da_el_mismo_mensaje(self):
        # bcrypt no acepta más de 72 bytes: antes esto cerraba el programa en el login.
        self.assertIsNone(self.usuarios.autenticar("ana", "x" * 100))
        self.assertIsNone(self.usuarios.autenticar("nadie", "x" * 100))

    def test_no_se_crea_usuario_con_clave_muy_larga(self):
        with self.assertRaises(ValueError):
            self.usuarios.crear("luis", "ñ" * 40, "agente")  # 40 letras, pero 80 bytes


if __name__ == "__main__":
    unittest.main()
