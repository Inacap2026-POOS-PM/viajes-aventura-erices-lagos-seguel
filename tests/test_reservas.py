"""Pruebas del paso 12 (reservas con control de cupos). Ejecutar: python -m unittest"""
import os
import secrets
import tempfile
import unittest
from datetime import date, timedelta

from infraestructura.conexion import conectar, crear_tablas
from infraestructura.reserva_repositorio import ReservaRepositorio
from infraestructura.usuario_repositorio import UsuarioRepositorio


class PruebaReservas(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.mkdtemp()
        self.ruta = os.path.join(carpeta, "prueba.db")
        self.conexion = conectar(self.ruta)
        crear_tablas(self.conexion)
        # Usuario que registra las reservas (clave al azar, no queda escrita en el código).
        self.agente = UsuarioRepositorio(self.conexion).crear(
            "agente1", secrets.token_urlsafe(12) + "a1", "agente"
        )
        with self.conexion:
            self.conexion.execute(
                "INSERT INTO cliente (cli_rut, cli_nombre, cli_apellido, cli_correo, cli_telefono) "
                "VALUES (?, ?, ?, ?, ?)",
                ("11111111-1", "Pedro", "Soto", "pedro@ejemplo.cl", "912345678"),
            )
            self.conexion.execute(
                "INSERT INTO paquete_viaje (usu_id, paq_nombre, paq_fecha_inicio, "
                "paq_fecha_termino, paq_cupos, paq_precio) VALUES (?, ?, ?, ?, ?, ?)",
                (self.agente.id, "Sur de Chile", str(date.today() + timedelta(days=30)),
                 str(date.today() + timedelta(days=37)), 3, 450000),
            )
        self.reservas = ReservaRepositorio(self.conexion)

    def tearDown(self):
        self.conexion.close()

    def cupos(self):
        return self.conexion.execute(
            "SELECT paq_cupos FROM paquete_viaje WHERE paq_id = 1"
        ).fetchone()[0]

    def test_reservar_baja_los_cupos_segun_las_personas(self):
        self.reservas.crear(self.agente.id, cliente_id=1, paquete_id=1, cantidad_personas=2)
        self.assertEqual(self.cupos(), 1)

    def test_sin_cupos_suficientes_no_guarda_nada(self):
        self.reservas.crear(self.agente.id, 1, 1, cantidad_personas=3)
        with self.assertRaises(ValueError):
            self.reservas.crear(self.agente.id, 1, 1, cantidad_personas=1)
        self.assertEqual(self.cupos(), 0)
        self.assertEqual(len(self.reservas.historial()), 1)

    def test_pedir_mas_personas_que_cupos_no_descuenta(self):
        with self.assertRaises(ValueError):
            self.reservas.crear(self.agente.id, 1, 1, cantidad_personas=4)
        with self.assertRaises(ValueError):
            self.reservas.crear(self.agente.id, 1, 1, cantidad_personas=0)
        self.assertEqual(self.cupos(), 3)
        self.assertEqual(len(self.reservas.historial()), 0)

    def test_si_falla_el_insert_se_devuelve_el_cupo(self):
        # Cliente inexistente: la llave foránea hace fallar el INSERT y
        # el "with conexion" deshace también el descuento de cupos.
        with self.assertRaises(Exception):
            self.reservas.crear(self.agente.id, cliente_id=999, paquete_id=1)
        self.assertEqual(self.cupos(), 3)

    def test_la_reserva_sigue_al_reiniciar(self):
        self.reservas.crear(self.agente.id, 1, 1)
        self.conexion.close()
        self.conexion = conectar(self.ruta)
        historial = ReservaRepositorio(self.conexion).historial()
        self.assertEqual(len(historial), 1)
        self.assertEqual(historial[0].cliente, "Pedro Soto")


if __name__ == "__main__":
    unittest.main()
