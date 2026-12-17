# Requerimientos Funcionales
| ID | Módulo | Descripción | Prioridad | Criterio de Aceptación |
| --- | --- | --- | --- | --- |
| RF-001 | Destino | El sistema debe permitir al administrador registrar destinos con nombre, descripción y precio. | Alta | El destino registrado aparece en el listado. No se aceptan nombre ni descripción vacíos, ni un precio negativo o con letras. |
| RF-002 | Destino | El sistema debe permitir al administrador modificar y/o eliminar un destino. | Alta | Confirmación de los cambios realizados y la correcta modificación y/o eliminación de un destino. |
| RF-003 | Paquete Turístico | El sistema debe permitir al administrador crear, modificar y/o eliminar paquetes turísticos. | Alta | Sistema registre la creación, modificación y/o eliminación del paquete turístico. |
| RF-004 | Paquete Turístico | El sistema debe permitir al administrador ingresar la cantidad de paquetes disponibles para la venta. | Alta | El sistema verifique que la cantidad sea positiva y la registre. |
| RF-005 | Paquete Turístico | El sistema debe permitir al administrador ingresar y establecer fechas específicas para cada paquete turístico. | Alta | Las fechas deben ser ingresadas y verificadas correctamente para cada paquete turístico. |
| RF-006 | Paquete Turístico | El sistema debe permitir al administrador ingresar, modificar y eliminar los costos asociados. | Alta | Los costos asociados deben ser modificables y se debe permitir su creación y eliminacion. |
| RF-007 | Destino - Paquete Turístico | El sistema debe permitir al agente de ventas consultar la disponibilidad de los paquetes y destinos. | Alta | Se listan solo los paquetes activos, con cupos y que aún no empiezan, con sus fechas, destinos, cupos, precio y costos opcionales. Un paquete sin cupos o que ya empezó no aparece. |
| RF-008 | Reservas | El sistema debe permitir al administrador acceder y consultar el historial de reservas. | Alta | Solo el administrador ve la opción. El historial muestra de cada reserva la fecha, el cliente, el paquete, la cantidad de personas, el estado (confirmada, anulada o vendida) y el total si se vendió. |
| RF-009 | Usuario | El sistema debe permitir al administrador registrar usuarios. | Alta | Los usuarios registrados deben quedar guardados en la base de datos verificando y validando los datos. |
| RF-010 | Paquete Turístico | El sistema debe permitir al agente de ventas obtener el costo final, incluyendo el costo de los viajes seleccionados junto con el costo asociado. | Alta | El total de la venta es (precio del paquete + costos elegidos) × cantidad de personas, y se muestra en el recibo. Ejemplo: 2 personas, paquete de $100.000 y seguro de $5.000 dan $210.000. |
| RF-011 | Reserva | El sistema debe almacenar las reservas de paquetes en una base de datos. | Alta | La reserva queda guardada con su cliente, paquete, cantidad de personas, fecha y estado, y sigue ahí al cerrar y volver a abrir el programa. |
| RF-012 | Usuario | El sistema debe validar los datos ingresados por el agente de ventas, indicando los errores que se cometen al insertarlos. | Alta | Los datos ingresados deben ser validados y debe indicar por pantalla los errores cometidos. |
| RF-013 | Paquete Turístico | El sistema debe permitir seleccionar los distintos costos asociados que pueda consumir un cliente. | Alta | Se seleccione un costo asociado y se agregue al costo del paquete turístico. |
| RF-014 | Usuario | El sistema debe permitir iniciar sesión con usuario y contraseña. | Alta | Se verifiquen los datos ingresados y permita al usuario ingresar al sistema. |
| RF-015 | Destino | El sistema debe permitir visualizar los destinos creados por el administrador. | Alta | Se muestren los destinos registrados en pantalla. |
# Requerimientos No Funcionales
| ID | Módulo | Descripción | Prioridad | Criterio de Aceptación |
| --- | --- | --- | --- | --- |
| RNF-001 | Seguridad | Las credenciales no se escriben en el código ni se suben al repositorio: la clave del primer administrador se lee desde el archivo `.env`, que está en `.gitignore`. | Alta | En el código no hay contraseñas escritas y `git ls-files` no muestra el `.env`. |
| RNF-002 | Seguridad | Las contraseñas se guardan con hash bcrypt | Alta | Al abrir la base de datos, no se pueden leer. |
| RNF-003 | Seguridad | Todas las consultas son parametrizadas. | Alta | Los datos se ingresan a través de parámetros establecidos para prevenir inyecciones SQL. |
| RNF-004 | Persistencia | Los datos se mantienen al cerrar el programa. | Alta | Los registros ingresados se guarden en la base de datos. |
| RNF-005 | Integridad | Reversión automática de transacciones fallidas. | Alta | Incluir Rollback para el ingreso de datos. |
| RNF-006 | Arquitectura | El código se separa en capas: `dominio/` (clases del negocio), `infraestructura/` (base de datos) y las pantallas de consola (`main.py`, `pantallas.py`, `entrada.py`). | Alta | Ningún archivo de `dominio/` importa `sqlite3` ni ejecuta SQL; todas las consultas están en `infraestructura/`. |
| RNF-007 | Usabilidad | El usuario puede corregir un dato o salir de una opción sin perder el trabajo ni cerrar el programa. | Media | Un dato incorrecto muestra el error y se vuelve a pedir; escribir `cancelar` vuelve al menú sin guardar. |
| RNF-008 | Validación | Los datos se validan antes de guardarse: RUT con dígito verificador, correo, teléfono, fechas, montos y cupos no negativos y contraseña de al menos 8 caracteres. | Alta | Con un dato inválido aparece un mensaje claro y no se guarda nada (lo comprueban las pruebas de `tests/`). |
