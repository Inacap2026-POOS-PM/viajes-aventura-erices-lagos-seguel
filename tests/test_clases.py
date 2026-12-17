"""Pruebas de las clases del dominio (diagrama de clases). Ejecutar: python -m unittest"""
import unittest

from dominio.agente import AgenteDeViaje
from dominio.cliente import Cliente
from dominio.destino import Destino
from dominio.paquete import PaqueteTuristico
from dominio.persona import Persona


class PruebaClases(unittest.TestCase):
    def test_calcular_costo_suma_los_destinos(self):
        # "Listo cuando" de la issue #11.
        destinos = [Destino("Pucón", "Volcán", 100000), Destino("Chiloé", "Isla", 150000)]
        paquete = PaqueteTuristico("Sur", "2027-01-10", "2027-01-17", 5, 0, destinos)
        self.assertEqual(paquete.calcular_costo(), 250000)

    def test_persona_es_abstracta(self):
        with self.assertRaises(TypeError):
            Persona("11111111-1", "Ana", "Soto", "ana@ejemplo.cl", "912345678")

    def test_cada_persona_se_describe_a_su_manera(self):
        # Polimorfismo: el mismo método describir() da textos distintos.
        cliente = Cliente("11.111.111-1", "Pedro", "Soto", "pedro@ejemplo.cl", "+56912345678")
        agente = AgenteDeViaje("11.111.111-1", "Ana", "Rojas", "ana@ejemplo.cl",
                               "+56987654321", 650000, "2026-12-01")
        personas = [cliente, agente]
        self.assertTrue(all(isinstance(p, Persona) for p in personas))
        self.assertEqual(
            [p.describir() for p in personas],
            ["Pedro Soto, RUT 11111111-1", "Agente Ana Rojas, RUT 11.111.111-1"],
        )

    def test_agente_no_acepta_sueldo_negativo(self):
        with self.assertRaises(ValueError):
            AgenteDeViaje("1-9", "Ana", "Rojas", "a@b.cl", "912345678", -1, "2026-12-01")


if __name__ == "__main__":
    unittest.main()
