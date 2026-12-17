"""Pantallas de consola: cada función es una opción del menú.
Piden los datos con entrada.py y los guardan usando los repositorios."""
from datetime import date

from dominio.cliente import validar_correo, validar_rut, validar_telefono
from dominio.paquete import PaqueteTuristico
from dominio.validaciones import LARGO_DESCRIPCION, validar_nombre_persona, validar_texto
from entrada import (
    avisar_cancelar, confirmar, ejecutar_menu, elegir, elegir_varios, pedir_clave_nueva,
    pedir_entero, pedir_fecha, pedir_opcion, pedir_validado,
)
from infraestructura.usuario_repositorio import ROLES_VALIDOS
from infraestructura.venta_repositorio import METODOS_PAGO


# Validadores de textos: revisan cada dato apenas se escribe, no al final.
def _nombre(texto):
    return validar_nombre_persona(texto, "el nombre")


def _apellido(texto):
    return validar_nombre_persona(texto, "el apellido")


def _descripcion(texto):
    return validar_texto(texto, "la descripción", LARGO_DESCRIPCION)


def _observaciones(texto):
    return validar_texto(texto, "las observaciones", LARGO_DESCRIPCION, obligatorio=False)


def _nombre_paquete(texto):
    return validar_texto(texto, "el nombre del paquete")


def _nombre_costo(texto):
    return validar_texto(texto, "el nombre del costo")


def mostrar(objetos, mensaje_vacio):
    if not objetos:
        print(mensaje_vacio)
    for objeto in objetos:
        print(objeto)


# ---------- Usuarios y clientes ----------

def registrar_usuario(usuarios):
    avisar_cancelar()
    usuario = pedir_validado("Nombre de usuario (sin espacios ni tildes): ",
                             usuarios.validar_nombre_nuevo)
    rol = pedir_opcion("Rol (administrador/agente): ", ROLES_VALIDOS)
    nuevo = usuarios.crear(usuario, pedir_clave_nueva(), rol)
    print(f"Usuario creado: {nuevo.describir()}")


def registrar_cliente(clientes):
    avisar_cancelar()
    while True:
        rut = pedir_validado("RUT (12345678-5): ", validar_rut)
        if clientes.buscar_por_rut(rut) is None:
            break
        print("Ya existe un cliente con ese RUT.")
    cliente = clientes.crear(
        rut,
        pedir_validado("Nombre: ", _nombre),
        pedir_validado("Apellido: ", _apellido),
        pedir_validado("Correo: ", validar_correo),
        pedir_validado("Teléfono: ", validar_telefono),
        pedir_validado("Observaciones (Enter si no hay): ", _observaciones, opcional=True),
    )
    print(f"Cliente registrado: {cliente.describir()}")


# ---------- Reservas y ventas ----------

def consultar_disponibilidad(paquetes, destinos, costos):
    print("\nPaquetes disponibles:")
    disponibles = paquetes.disponibles()
    if not disponibles:
        print("No hay paquetes disponibles.")
    for paquete in disponibles:
        print(paquete)
        for costo in costos.listar(paquete.id):
            print(f"    Extra opcional: {costo.nombre}, ${costo.monto} por persona")
    print("\nDestinos:")
    mostrar(destinos.listar(), "No hay destinos.")


def hacer_reserva(usuario, reservas, paquetes, clientes):
    disponibles = paquetes.disponibles()
    if not disponibles:
        print("No hay paquetes disponibles.")
        return
    avisar_cancelar()
    paquete = elegir("Número del paquete: ", disponibles)
    while True:
        cliente = clientes.buscar_por_rut(pedir_validado("RUT del cliente: ", validar_rut))
        if cliente is not None:
            break
        print("No existe un cliente con ese RUT. Cancela y regístralo, o escribe otro.")
    personas = pedir_entero("Cantidad de personas: ", minimo=1, maximo=paquete.cupos)
    reservas.crear(usuario.id, cliente.id, paquete.id, personas)
    print(f"Reserva guardada para {cliente.describir()}.")


def anular_reserva(reservas):
    confirmadas = reservas.confirmadas()
    if not confirmadas:
        print("No hay reservas confirmadas.")
        return
    avisar_cancelar()
    reserva = elegir("Número de la reserva: ", confirmadas)
    confirmar("¿Anular esta reserva?")
    reservas.anular(reserva.id)
    print("Reserva anulada. Los cupos volvieron al paquete.")


def registrar_venta(usuario, ventas, reservas, costos):
    confirmadas = reservas.confirmadas()
    if not confirmadas:
        print("No hay reservas confirmadas para vender.")
        return
    avisar_cancelar()
    reserva = elegir("Número de la reserva: ", confirmadas)
    elegidos = []
    extras = costos.listar(reserva.paquete_id)
    if extras:
        print("Costos asociados que puede agregar el cliente:")
        elegidos = elegir_varios(
            "Números separados por coma (Enter si no quiere ninguno): ", extras, opcional=True
        )
    metodo = pedir_opcion(f"Método de pago ({'/'.join(METODOS_PAGO)}): ", METODOS_PAGO)
    confirmar("¿Registrar la venta?")
    venta = ventas.registrar(usuario.id, reserva.id, metodo, [c.id for c in elegidos])
    print(venta.generar_recibo())


def ver_historial(reservas):
    mostrar(reservas.historial(), "Todavía no hay reservas.")


# ---------- Ocultar y recuperar (igual para destinos, paquetes y costos) ----------

def ocultar(repositorio, activos):
    if not activos:
        print("No hay nada que eliminar.")
        return
    avisar_cancelar()
    objeto = elegir("Número que quieres eliminar: ", activos)
    confirmar("¿Eliminar? Después se puede recuperar")
    repositorio.ocultar(objeto.id)
    print("Eliminado.")


def recuperar(repositorio, ocultos):
    if not ocultos:
        print("No hay nada que recuperar.")
        return
    avisar_cancelar()
    objeto = elegir("Número que quieres recuperar: ", ocultos)
    repositorio.recuperar(objeto.id)
    print("Recuperado.")


# ---------- Destinos ----------

def ingresar_destino(usuario, destinos):
    avisar_cancelar()
    destino = destinos.crear(
        usuario.id,
        pedir_validado("Nombre del destino: ", destinos.revisar_nombre),
        pedir_validado("Descripción: ", _descripcion),
        pedir_entero("Precio por persona: "),
    )
    print(f"Destino guardado: {destino}")


def modificar_destino(destinos):
    activos = destinos.listar()
    if not activos:
        print("No hay destinos.")
        return
    avisar_cancelar()
    destino = elegir("Número del destino: ", activos)
    print("Presiona Enter para dejar un dato como está.")
    nombre = pedir_validado("Nombre: ", lambda texto: destinos.revisar_nombre(texto, destino),
                            actual=destino.nombre)
    descripcion = pedir_validado("Descripción: ", _descripcion, actual=destino.descripcion)
    precio = pedir_entero("Precio por persona: ", actual=destino.precio)
    confirmar("¿Guardar los cambios?")
    destinos.modificar(destino.id, nombre, descripcion, precio)
    print("Destino modificado. El precio de los paquetes ya creados no cambia.")


def menu_destinos(usuario, destinos):
    ejecutar_menu("DESTINOS", [
        ("Ver destinos", lambda: mostrar(destinos.listar(), "No hay destinos.")),
        ("Ingresar destino", lambda: ingresar_destino(usuario, destinos)),
        ("Modificar destino", lambda: modificar_destino(destinos)),
        ("Eliminar destino", lambda: ocultar(destinos, destinos.listar())),
        ("Recuperar destino", lambda: recuperar(destinos, destinos.listar(activos=False))),
    ], "Volver")


# ---------- Paquetes ----------

def ingresar_paquete(usuario, paquetes, destinos):
    activos = destinos.listar()
    if not activos:
        print("Primero debes ingresar al menos un destino.")
        return
    avisar_cancelar()
    elegidos = elegir_varios("Números de los destinos, separados por coma: ", activos)
    nombre = pedir_validado("Nombre del paquete: ", _nombre_paquete)
    inicio = pedir_fecha("Fecha de inicio (AAAA-MM-DD): ", desde=date.today().isoformat())
    termino = pedir_fecha("Fecha de término (AAAA-MM-DD): ", desde=inicio)
    cupos = pedir_entero("Cupos disponibles: ", minimo=1)
    suma = PaqueteTuristico(nombre, inicio, termino, cupos, 0, elegidos).calcular_costo()
    print(f"Suma de los destinos: ${suma}. Es el precio sugerido; Enter lo acepta.")
    precio = pedir_entero("Precio por persona: ", minimo=1, actual=suma)
    paquete = paquetes.crear(usuario.id, nombre, inicio, termino, cupos, precio,
                             [destino.id for destino in elegidos])
    print(f"Paquete guardado: {paquete}")


def modificar_paquete(paquetes, destinos):
    activos = paquetes.listar()
    if not activos:
        print("No hay paquetes.")
        return
    avisar_cancelar()
    paquete = elegir("Número del paquete: ", activos)
    print("Presiona Enter para dejar un dato como está.")
    elegidos = elegir_varios(
        "Números de los destinos, separados por coma: ", destinos.listar(),
        actual=",".join(str(destino.id) for destino in paquete.destinos),
    )
    nombre = pedir_validado("Nombre: ", _nombre_paquete, actual=paquete.nombre)
    # Un paquete que ya empezó puede conservar su fecha de inicio.
    inicio = pedir_fecha("Fecha de inicio: ", actual=paquete.fecha_inicio,
                         desde=min(date.today().isoformat(), paquete.fecha_inicio))
    termino = pedir_fecha("Fecha de término: ", desde=inicio, actual=paquete.fecha_termino)
    cupos = pedir_entero("Cupos que quedan: ", actual=paquete.cupos)
    suma = PaqueteTuristico(nombre, inicio, termino, cupos, 0, elegidos).calcular_costo()
    print(f"Suma de los destinos: ${suma}")
    precio = pedir_entero("Precio por persona: ", minimo=1, actual=paquete.precio)
    confirmar("¿Guardar los cambios?")
    paquetes.modificar(paquete.id, nombre, inicio, termino, cupos, precio,
                       [destino.id for destino in elegidos])
    print("Paquete modificado.")


def menu_paquetes(usuario, paquetes, destinos):
    ejecutar_menu("PAQUETES", [
        ("Ver paquetes", lambda: mostrar(paquetes.listar(), "No hay paquetes.")),
        ("Ingresar paquete", lambda: ingresar_paquete(usuario, paquetes, destinos)),
        ("Modificar paquete", lambda: modificar_paquete(paquetes, destinos)),
        ("Eliminar paquete", lambda: ocultar(paquetes, paquetes.listar())),
        ("Recuperar paquete", lambda: recuperar(paquetes, paquetes.listar(activos=False))),
    ], "Volver")


# ---------- Costos asociados ----------

def ingresar_costo(costos, paquete):
    avisar_cancelar()
    costo = costos.crear(paquete.id, pedir_validado("Nombre del costo: ", _nombre_costo),
                         pedir_entero("Monto por persona: "))
    print(f"Costo guardado: {costo}")


def modificar_costo(costos, paquete):
    activos = costos.listar(paquete.id)
    if not activos:
        print("Este paquete no tiene costos asociados.")
        return
    avisar_cancelar()
    costo = elegir("Número del costo: ", activos)
    print("Presiona Enter para dejar un dato como está.")
    nombre = pedir_validado("Nombre: ", _nombre_costo, actual=costo.nombre)
    monto = pedir_entero("Monto por persona: ", actual=costo.monto)
    confirmar("¿Guardar los cambios?")
    costos.modificar(costo.id, nombre, monto)
    print("Costo modificado.")


def menu_costos(costos, paquetes):
    activos = paquetes.listar()
    if not activos:
        print("Primero debes ingresar al menos un paquete.")
        return
    avisar_cancelar()
    paquete = elegir("¿De qué paquete son los costos? Número: ", activos)
    ejecutar_menu(f"COSTOS DE {paquete.nombre.upper()}", [
        ("Ver costos", lambda: mostrar(costos.listar(paquete.id), "No hay costos.")),
        ("Ingresar costo", lambda: ingresar_costo(costos, paquete)),
        ("Modificar costo", lambda: modificar_costo(costos, paquete)),
        ("Eliminar costo", lambda: ocultar(costos, costos.listar(paquete.id))),
        ("Recuperar costo",
         lambda: recuperar(costos, costos.listar(paquete.id, activos=False))),
    ], "Volver")
