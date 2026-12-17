# Modelo Relacional

![Modelo Relacional](image/06_modelo_tablas.png)

## Cambios después del diagrama

El diagrama muestra el diseño original. Al programar se agregó lo siguiente
(ver `db/01_esquema.sql`):

| Cambio | Para qué |
| --- | --- |
| Tabla `costo_asociado` (`cos_id` PK, `paq_id` FK, `cos_nombre`, `cos_monto`, `cos_activo`). Un paquete tiene 0 o más costos. | Crear, modificar, eliminar y elegir costos asociados (RF-006 y RF-013). |
| Columnas `des_activo` y `paq_activo` (1 = activo, 0 = oculto). | Eliminar de forma reversible (HU-002, HU-005). |
| `usuario.adv_id` es opcional. | El administrador no es un agente de ventas. |
