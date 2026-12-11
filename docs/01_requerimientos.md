# Requerimientos Funcionales
| ID | Módulo | Descripción | Prioridad | Criterio de Aceptación |
| --- | --- | --- | --- | --- |
| RF-001 | Destino | El sistema debe permitir al administrador registrar (nombre, lugar, precio, fechas) de los destinos. | Alta |  |
| RF-002 | Destino | El sistema debe permitir al administrador modificar y/o eliminar un destino. | Alta |  |
| RF-003 | Paquete Turístico | El sistema debe permitir al administrador crear y eliminar paquetes turísticos eligiendo los distintos destinos ya creados. | Alta |  |
| RF-004 | Paquete Turístico | El sistema debe permitir al administrador ingresar la cantidad de paquetes disponibles para la venta. |  |  |
| RF-005 | Paquete Turístico | El sistema debe permitir al administrador ingresar y establecer fechas específicas para cada paquete turístico. | Alta |  |
| RF-006 | Paquete Turístico | El sistema debe permitir al administrador ingresar, modificar y eliminar los costos asociados. |  |  |
| RF-007 | Destino - Paquete Turístico | El sistema debe permitir al usuario consultar la disponibilidad de los paquetes y destinos. |  |  |
| RF-008 | Reservas | El sistema debe permitir al administrador acceder y consultar el historial de reservas. |  |  |
| RF-009 | Usuario | El sistema debe permitir al administrador registrar usuarios. |  |  |
| RF-010 | Paquete Turístico | El sistema debe permitir al usuario obtener el costo final, incluyendo el costo de los viajes seleccionados junto con el costo asociado. |  |  |
| RF-011 | Reserva | El sistema debe realizar y almacenar reservas de paquetes y lugares en una base de datos. |  |  |
| RF-012 | Usuario | El sistema debe validar los datos ingresados por el usuario, indicando los errores que se cometen al insertarlos. |  |  |
| RF-013 | Paquete Turístico | El sistema debe permitir seleccionar los distintos costos asociados que pueda consumir un cliente. |  |  |
| RF-014 | Usuario | El sistema debe permitir iniciar sesión con usuario y contraseña. |  |  |
| RF-015 | Destino | El sistema debe permitir visualizar los destinos creados por el administrador | Alta |  |
# Requerimientos No Funcionales
| ID | Módulo | Descripción | Prioridad | Criterio de Aceptación |
| --- | --- | --- | --- | --- |
| RNF-001 | Seguridad | El sistema debe proteger las credenciales y los datos sensibles a través de encriptación. |  |  |
| RNF-002 | Seguridad | Las contraseñas se guardan con hash bcrypt | Alta | Al abrir la base de datos, no se pueden leer. |
| RNF-003 | Seguridad | Todas las consultas son parametrizadas. | Alta |  |
| RNF-004 | Persistencia | Los datos se mantienen al cerrar el programa. | Alta |  |
| RNF-005 | Integridad | Reversión automática de transacciones fallidas. | Alta | Incluir Rollback para el ingreso de datos. |