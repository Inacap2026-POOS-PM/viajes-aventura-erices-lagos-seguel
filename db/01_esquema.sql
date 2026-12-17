-- Esquema de la base de datos de Viajes Aventura (SQLite).
-- Sigue el modelo relacional de docs/06_modelo.md (mismos nombres de tablas y columnas).
-- Se puede ejecutar muchas veces: CREATE TABLE IF NOT EXISTS no borra datos.
-- SQLite acepta los tipos VARCHAR, DECIMAL y DATETIME del modelo.

CREATE TABLE IF NOT EXISTS agente_ventas (
    adv_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    adv_rut           VARCHAR(10)  NOT NULL UNIQUE,
    adv_nombre        VARCHAR(50)  NOT NULL,
    adv_apellido      VARCHAR(50)  NOT NULL,
    adv_correo        VARCHAR(80)  NOT NULL,
    adv_telefono      VARCHAR(12)  NOT NULL,
    adv_sueldo_base   DECIMAL(8,2) NOT NULL,
    adv_fecha_inicio  DATETIME     NOT NULL,
    adv_fecha_termino DATETIME
);

-- adv_id es opcional: el administrador no es un agente de ventas
-- (en el modelo aparece obligatorio; pendiente de conversar con el grupo).
CREATE TABLE IF NOT EXISTS usuario (
    usu_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    adv_id         INTEGER REFERENCES agente_ventas(adv_id),
    usu_usuario    VARCHAR(50)  NOT NULL UNIQUE,
    usu_contrasena VARCHAR(256) NOT NULL,  -- solo el hash bcrypt, nunca la clave
    usu_rol        VARCHAR(20)  NOT NULL CHECK (usu_rol IN ('administrador', 'agente'))
);

CREATE TABLE IF NOT EXISTS cliente (
    cli_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    cli_rut           VARCHAR(10)   NOT NULL UNIQUE,
    cli_nombre        VARCHAR(100)  NOT NULL,
    cli_apellido      VARCHAR(100)  NOT NULL,
    cli_correo        VARCHAR(80)   NOT NULL,
    cli_telefono      VARCHAR(12)   NOT NULL,
    cli_observaciones VARCHAR(1024)
);

CREATE TABLE IF NOT EXISTS destino (
    des_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    usu_id          INTEGER       NOT NULL REFERENCES usuario(usu_id),
    des_nombre      VARCHAR(100)  NOT NULL,
    des_descripcion VARCHAR(1024) NOT NULL,
    des_precio      DECIMAL(8,2)  NOT NULL CHECK (des_precio >= 0),
    des_activo      INTEGER       NOT NULL DEFAULT 1  -- 0 = oculto (se puede recuperar)
);

CREATE TABLE IF NOT EXISTS paquete_viaje (
    paq_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    usu_id            INTEGER      NOT NULL REFERENCES usuario(usu_id),
    paq_nombre        VARCHAR(100) NOT NULL,
    paq_fecha_inicio  DATETIME     NOT NULL,
    paq_fecha_termino DATETIME     NOT NULL,
    paq_cupos         INTEGER      NOT NULL CHECK (paq_cupos >= 0),
    paq_precio        DECIMAL(8,2) NOT NULL CHECK (paq_precio >= 0),
    paq_activo        INTEGER      NOT NULL DEFAULT 1  -- 0 = oculto (se puede recuperar)
);

CREATE TABLE IF NOT EXISTS paquete_destino (
    des_id INTEGER NOT NULL REFERENCES destino(des_id),
    paq_id INTEGER NOT NULL REFERENCES paquete_viaje(paq_id),
    PRIMARY KEY (des_id, paq_id)
);

-- Extras opcionales de un paquete (RF-006 y RF-013). El cliente elige cuáles paga.
CREATE TABLE IF NOT EXISTS costo_asociado (
    cos_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    paq_id     INTEGER      NOT NULL REFERENCES paquete_viaje(paq_id),
    cos_nombre VARCHAR(100) NOT NULL,
    cos_monto  DECIMAL(8,2) NOT NULL CHECK (cos_monto >= 0),
    cos_activo INTEGER      NOT NULL DEFAULT 1  -- 0 = oculto (se puede recuperar)
);

CREATE TABLE IF NOT EXISTS reserva (
    res_id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    usu_id                 INTEGER     NOT NULL REFERENCES usuario(usu_id),
    cli_id                 INTEGER     NOT NULL REFERENCES cliente(cli_id),
    paq_id                 INTEGER     NOT NULL REFERENCES paquete_viaje(paq_id),
    res_fecha_reserva      DATETIME    NOT NULL,
    res_estado             VARCHAR(20) NOT NULL DEFAULT 'confirmada',
    res_cantidad_personas  INTEGER     NOT NULL CHECK (res_cantidad_personas > 0)
);

CREATE TABLE IF NOT EXISTS venta (
    ven_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    res_id           INTEGER     NOT NULL REFERENCES reserva(res_id),
    usu_id           INTEGER     NOT NULL REFERENCES usuario(usu_id),
    ven_fecha_venta  DATETIME    NOT NULL,
    ven_metodo_pago  VARCHAR(20) NOT NULL
);

CREATE TABLE IF NOT EXISTS detalle_venta (
    det_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    ven_id              INTEGER      NOT NULL REFERENCES venta(ven_id),
    det_descripcion     VARCHAR(256) NOT NULL,
    det_cantidad        INTEGER      NOT NULL,
    det_precio_unitario DECIMAL(8,2) NOT NULL,
    det_total           DECIMAL(8,2) NOT NULL,
    det_fecha_emision   DATETIME     NOT NULL
);
