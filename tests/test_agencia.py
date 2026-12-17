"""Pruebas de clientes, destinos, paquetes, costos, anulaciones y ventas.
Ejecutar: python -m unittest"""
import secrets
import unittest
from datetime import date, timedelta

from infraestructura.cliente_repositorio import ClienteRepositorio
from infraestructura.conexion import conectar, crear_tablas
from infraestructura.costo_repositorio import CostoRepositorio
from infraestructura.destino_repositorio import DestinoRepositorio
from infraestructura.paquete_repositorio import PaqueteRepositorio
from infraestructura.reserva_repositorio import ReservaRepositorio
from infraestructura.usuario_repositorio import UsuarioRepositorio
from infraestructura.venta_repositorio import VentaRepositorio


def en_dias(dias):
    return str(date.today() + timedelta(days=dias))


class PruebaAgencia(unittest.TestCase):
    def setUp(self):
        self.conexion = conectar(":memory:")
        crear_tablas(self.conexion)
        self.usuario = UsuarioRepositorio(self.conexion).crear(
            "admin1", secrets.token_urlsafe(12) + "a1", "administrador"
        )
        self.clientes = ClienteRepositorio(self.conexion)
        self.destinos = DestinoRepositorio(self.conexion)
        self.paquetes = PaqueteRepositorio(self.conexion)
        self.costos = CostoRepositorio(self.conexion)
        self.reservas = ReservaRepositorio(self.conexion)
        self.ventas = VentaRepositorio(self.conexion)

        self.cliente = self.clientes.crear(
            "11.111.111-1", "Pedro", "Soto", "pedro@ejemplo.cl", "+56912345678"
        )
        self.destino = self.destinos.crear(self.usuario.id, "Pucón", "Volcán y lago", 100000)
        self.paquete = self.crear_paquete("Sur")

    def tearDown(self):
        self.conexion.close()

    def crear_paquete(self, nombre, inicio=30, termino=37, destinos_ids=None):
        return self.paquetes.crear(self.usuario.id, nombre, en_dias(inicio), en_dias(termino),
                                   5, 100000, destinos_ids or [self.destino.id])

    def reservar(self, personas=2):
        return self.reservas.crear(self.usuario.id, self.cliente.id, self.paquete.id, personas)

    def cupos(self):
        return self.paquetes.buscar_por_id(self.paquete.id).cupos

    def contar(self, tabla):
        return self.conexion.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]

    # Clientes
    def test_cliente_se_encuentra_con_o_sin_puntos(self):
        self.assertEqual(self.clientes.buscar_por_rut("11111111-1").nombre, "Pedro")
        self.assertEqual(self.clientes.buscar_por_rut("11.111.111-1").nombre, "Pedro")

    def test_cliente_con_datos_malos_no_se_guarda(self):
        buenos = ["12345678-5", "Ana", "Rojas", "ana@ejemplo.cl", "912345678"]
        malos = {0: "12345678-9", 1: " ", 2: " ", 3: "ana.ejemplo.cl", 4: "abc"}
        for posicion, valor in malos.items():
            datos = list(buenos)
            datos[posicion] = valor
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                self.clientes.crear(*datos)
        with self.assertRaises(ValueError):
            self.clientes.crear("11111111-1", *buenos[1:])  # RUT repetido
        self.assertEqual(self.contar("cliente"), 1)

    # Destinos y paquetes
    def test_destino_se_modifica_se_oculta_y_se_recupera(self):
        otro = self.destinos.crear(self.usuario.id, "Arica", "Playa", 50000)
        self.destinos.modificar(otro.id, "Arica", "Playa y desierto", 60000)
        self.assertEqual(self.destinos.buscar_por_id(otro.id).precio, 60000)
        self.destinos.ocultar(otro.id)
        self.assertEqual([d.nombre for d in self.destinos.listar()], ["Pucón"])
        self.destinos.recuperar(otro.id)
        self.assertEqual(len(self.destinos.listar()), 2)

    def test_destino_en_paquete_activo_no_se_oculta(self):
        with self.assertRaises(ValueError):
            self.destinos.ocultar(self.destino.id)
        self.paquetes.ocultar(self.paquete.id)
        self.destinos.ocultar(self.destino.id)
        with self.assertRaises(ValueError):  # su destino sigue oculto
            self.paquetes.recuperar(self.paquete.id)

    def test_paquete_con_destino_inexistente_no_guarda_nada(self):
        with self.assertRaises(ValueError):
            self.crear_paquete("Malo", destinos_ids=[self.destino.id, 99])
        self.assertEqual(self.contar("paquete_viaje"), 1)

    def test_paquete_oculto_o_vencido_no_se_puede_reservar(self):
        # Ya no se puede crear un paquete con fecha pasada: se simula uno antiguo.
        vencido = self.crear_paquete("Antiguo")
        with self.conexion:
            self.conexion.execute(
                "UPDATE paquete_viaje SET paq_fecha_inicio = ?, paq_fecha_termino = ? "
                "WHERE paq_id = ?", (en_dias(-10), en_dias(-3), vencido.id))
        self.assertEqual([p.nombre for p in self.paquetes.disponibles()], ["Sur"])
        with self.assertRaises(ValueError):
            self.reservas.crear(self.usuario.id, self.cliente.id, vencido.id, 1)
        self.paquetes.ocultar(self.paquete.id)
        self.assertEqual(self.paquetes.disponibles(), [])
        with self.assertRaises(ValueError):
            self.reservar()

    # Reservas y ventas
    def test_anular_devuelve_los_cupos_una_sola_vez(self):
        reserva_id = self.reservar(2)
        self.assertEqual(self.cupos(), 3)
        self.reservas.anular(reserva_id)
        self.assertEqual(self.cupos(), 5)
        with self.assertRaises(ValueError):
            self.reservas.anular(reserva_id)
        self.assertEqual(self.cupos(), 5)

    def test_venta_suma_el_paquete_y_los_costos_elegidos(self):
        seguro = self.costos.crear(self.paquete.id, "Seguro", 5000)
        self.costos.crear(self.paquete.id, "Cena", 20000)  # no elegido
        venta = self.ventas.registrar(self.usuario.id, self.reservar(2), "efectivo", [seguro.id])
        self.assertEqual(venta.calcular_total(), 2 * (100000 + 5000))
        self.assertEqual(self.reservas.historial()[0].total_vendido, 210000)
        self.assertEqual(self.contar("detalle_venta"), 2)

    def test_no_se_vende_dos_veces_ni_se_anula_lo_vendido(self):
        reserva_id = self.reservar()
        self.ventas.registrar(self.usuario.id, reserva_id, "debito")
        with self.assertRaises(ValueError):
            self.ventas.registrar(self.usuario.id, reserva_id, "debito")
        with self.assertRaises(ValueError):
            self.reservas.anular(reserva_id)
        self.assertEqual(self.contar("venta"), 1)

    def test_venta_con_costo_de_otro_paquete_no_guarda_nada(self):
        ajeno = self.costos.crear(self.crear_paquete("Norte").id, "Seguro", 5000)
        reserva_id = self.reservar()
        with self.assertRaises(ValueError):
            self.ventas.registrar(self.usuario.id, reserva_id, "efectivo", [ajeno.id])
        self.assertEqual(self.contar("venta"), 0)
        self.assertEqual(self.reservas.confirmadas()[0].id, reserva_id)

    def test_costo_se_modifica_se_oculta_y_se_recupera(self):
        costo = self.costos.crear(self.paquete.id, "Seguro", 5000)
        self.costos.modificar(costo.id, "Seguro total", 8000)
        self.costos.ocultar(costo.id)
        self.assertEqual(self.costos.listar(self.paquete.id), [])
        self.costos.recuperar(costo.id)
        self.assertEqual(self.costos.listar(self.paquete.id)[0].monto, 8000)

    # Base de datos
    def test_base_antigua_recibe_las_columnas_nuevas_sin_perder_datos(self):
        antigua = conectar(":memory:")
        antigua.execute("CREATE TABLE destino (des_id INTEGER PRIMARY KEY, usu_id INTEGER, "
                        "des_nombre TEXT, des_descripcion TEXT, des_precio INTEGER)")
        antigua.execute("INSERT INTO destino VALUES (1, 1, 'Arica', 'Playa', 50000)")
        antigua.commit()
        crear_tablas(antigua)
        crear_tablas(antigua)  # se puede repetir sin problemas
        self.assertEqual(DestinoRepositorio(antigua).listar()[0].nombre, "Arica")
        antigua.close()


if __name__ == "__main__":
    unittest.main()
