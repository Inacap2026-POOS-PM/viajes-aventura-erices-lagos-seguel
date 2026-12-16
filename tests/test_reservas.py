"""Pruebas del paso 12 (reservas con control de cupos). Ejecutar: python -m unittest"""
import os
import tempfile
import unittest

from infraestructura.conexion import conectar, crear_tablas
from infraestructura.reserva_repositorio import ReservaRepositorio


class PruebaReservas(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.mkdtemp()
        self.ruta = os.path.join(carpeta, "prueba.db")
        self.conexion = conectar(self.ruta)
        crear_tablas(self.conexion)
        with self.conexion:
            self.conexion.execute(
                "INSERT INTO cliente (rut, nombre) VALUES (?, ?)", ("11111111-1", "Pedro Soto")
            )
            self.conexion.execute(
                "INSERT INTO paquete (nombre, fecha_inicio, fecha_fin, cupos) VALUES (?, ?, ?, ?)",
                ("Sur de Chile", "2027-01-10", "2027-01-17", 1),
            )
        self.reservas = ReservaRepositorio(self.conexion)

    def tearDown(self):
        self.conexion.close()

    def cupos(self):
        return self.conexion.execute("SELECT cupos FROM paquete WHERE id = 1").fetchone()[0]

    def test_reservar_baja_un_cupo(self):
        self.reservas.crear(cliente_id=1, paquete_id=1)
        self.assertEqual(self.cupos(), 0)

    def test_sin_cupos_no_guarda_nada(self):
        self.reservas.crear(1, 1)
        with self.assertRaises(ValueError):
            self.reservas.crear(1, 1)
        self.assertEqual(self.cupos(), 0)
        self.assertEqual(len(self.reservas.historial()), 1)

    def test_si_falla_el_insert_se_devuelve_el_cupo(self):
        # Cliente inexistente: la llave foránea hace fallar el INSERT y
        # el "with conexion" deshace también el descuento del cupo.
        with self.assertRaises(Exception):
            self.reservas.crear(cliente_id=999, paquete_id=1)
        self.assertEqual(self.cupos(), 1)

    def test_la_reserva_sigue_al_reiniciar(self):
        self.reservas.crear(1, 1)
        self.conexion.close()
        self.conexion = conectar(self.ruta)
        self.assertEqual(len(ReservaRepositorio(self.conexion).historial()), 1)


if __name__ == "__main__":
    unittest.main()
