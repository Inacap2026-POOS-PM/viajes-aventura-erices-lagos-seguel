# Casos de uso

## Actores
| Actor | Qué viene a hacer |
|---|---|
| Administrador | Gestiona destinos (CU-001), costos asociados (CU-002), paquetes turísticos (CU-003) y registra a los usuarios (CU-004), permitiendole crear, modificar, actualizar y eliminar cada una de ellas. Además puede consultar el historial de reservas (CU-005). |
| Agente de ventas | Registra a los clientes (CU-006) y las ventas (CU-007). Además, gestiona las reservas de los paquetes turísticos (CU-008), permitiendole ver la disponibilidad de ellas (CU-009) y su eliminación en caso de que el cliente se retracte (CU-010). |
## Diagrama
![Diagrama de casos de uso](image/casos_de_uso.png)

## Trazabilidad
| Caso de uso | Actor | RF que cubre |
|---|---|---|
| CU-001 | Administrador | RF-001 RF-002 RF-011 RF-015 |
| CU-002 | Administrador | RF-006 |
| CU-003 | Administrador | RF-003 RF-004 RF-005 RF-011 |
| CU-004 | Administrador | RF-009 RF-014 |
| CU-005 | Administrador | RF-008 RF-011 |
| CU-006 | Agente de ventas | RF-012 |
| CU-007 | Agente de ventas | RF-010 RF-013 |
| CU-008 | Agente de ventas | RF-011 |
| CU-009 | Agente de ventas | RF-007 |
| CU-010 | Agente de ventas | RF-011 |

RF-014 (iniciar sesión) va con CU-004: las cuentas que registra el administrador son las que se usan para entrar al sistema. Ambos actores inician sesión antes de cualquier caso de uso.
