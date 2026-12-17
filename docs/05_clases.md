# Clases
Este documento contiene el diagrama de clases de la agencia de viajes.
# Diagrama
![Diagrama de Clases](image/05_clases.png)

## Del diagrama al código

| Clase del diagrama | Archivo |
| --- | --- |
| `Persona` (abstracta) | `dominio/persona.py` |
| `Cliente` | `dominio/cliente.py` |
| `AgenteDeViaje` | `dominio/agente.py` |
| `Usuario` | `dominio/usuario.py` |
| `Destino` | `dominio/destino.py` |
| `PaqueteTuristico` | `dominio/paquete.py` |
| `Reserva` | `dominio/reserva.py` |
| `Venta` y `DetalleVenta` | `dominio/venta.py` |
| `CostoAsociado` (agregada al programar, no está en la imagen) | `dominio/costo.py` |

### Decisiones
- **`Usuario` no hereda de `Persona`.** Un usuario es una *cuenta* para entrar al sistema
  (nombre de usuario, contraseña y rol), no una persona. Los datos personales del empleado
  están en `AgenteDeViaje`, unido a su cuenta 1 a 1 (`usuario.adv_id`). Así el
  administrador puede tener cuenta sin ser agente de ventas.
- **Herencia y polimorfismo:** `Cliente` y `AgenteDeViaje` heredan de `Persona`, que es
  abstracta, y cada una implementa `describir()` a su manera.
- **`CostoAsociado`:** extra opcional de un paquete (RF-006 y RF-013). Un paquete tiene 0 o
  más costos. Se agregó al programar; también está en `docs/06_modelo.md`.

### Dónde quedaron los métodos del diagrama
Las clases de `dominio/` solo guardan datos y hacen cálculos. Todo lo que lee o escribe en
la base de datos está en los repositorios de `infraestructura/` (ver RNF-006).

| Método del diagrama | En el código |
| --- | --- |
| `Usuario.validarUsuario()` | `UsuarioRepositorio.autenticar()` |
| `Usuario.registrarReserva()` | `ReservaRepositorio.crear()` |
| `Usuario.registrarVenta()`, `Venta.registrarVenta()` | `VentaRepositorio.registrar()` |
| `Usuario.ingresarDestino()`, `Destino.guardarDestino()` | `DestinoRepositorio.crear()` |
| `Destino.modificarDestino()` / `eliminarDestino()` | `DestinoRepositorio.modificar()` / `ocultar()` |
| `Usuario.ingresarPaquete()`, `PaqueteTuristico.guardarPaquete()` | `PaqueteRepositorio.crear()` |
| `PaqueteTuristico.modificarPaquete()` / `eliminarPaquete()` | `PaqueteRepositorio.modificar()` / `ocultar()` |
| `PaqueteTuristico.disponibilidad()` | `PaqueteRepositorio.disponibles()` |
| `PaqueteTuristico.descontarCupo()`, `Reserva.confirmarReserva()` | `ReservaRepositorio.crear()` (descuenta los cupos en el mismo paso) |
| `PaqueteTuristico.liberarCupo()`, `Reserva.anularReserva()` | `ReservaRepositorio.anular()` (devuelve los cupos) |
| `DetalleVenta.calcularTotal()` | `DetalleVenta.calcular_total()` |
| `DetalleVenta.generarRecibo()` | `Venta.generar_recibo()` |
| *(nuevo)* costo base del paquete | `PaqueteTuristico.calcular_costo()` |

**Eliminar** no borra: oculta el registro y se puede recuperar (`ocultar()` y `recuperar()`).
