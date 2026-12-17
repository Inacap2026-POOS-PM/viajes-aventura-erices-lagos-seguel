# Viajes Aventura

Aplicación de consola para una agencia de viajes. Se centra en la gestión de paquetes
turísticos, el registro y seguimiento de reservas, y la gestión del sistema.

**Qué problema resuelve:** la agencia necesita controlar quién entra al sistema, qué
paquetes ofrece y cuántos cupos le quedan a cada uno, para no vender más cupos de los que
existen y tener un historial de las reservas.

## Integrantes y roles

| Integrante | Rol |
| --- | --- |
| Francisco Lagos | Líder del proyecto |
| Gino Erices | Responsable de datos |
| Diego Seguel | Responsable de seguridad |
| Gino, Francisco y Diego | Responsables de calidad |

## Requisitos

- **Python:** probado con Python 3.14.
- **Base de datos:** SQLite. Viene incluida con Python, no hay que instalar nada. Cada
  integrante genera su propio archivo `agencia.db`, que no se sube al repositorio.
- **Librerías** (en `requirements.txt`):
  - `bcrypt` (>= 4.0): guarda las contraseñas como hash.
  - `python-dotenv` (>= 1.0): lee la configuración desde el archivo `.env`.

## Instalación paso a paso

1. Clonar el repositorio y entrar a la carpeta:
   ```
   git clone https://github.com/Inacap2026-POOS-PM/viajes-aventura-erices-lagos-seguel.git
   cd viajes-aventura-erices-lagos-seguel
   ```
2. Instalar las librerías:
   ```
   pip install -r requirements.txt
   ```
3. Crear el archivo `.env` a partir del ejemplo:
   ```
   copy .env.example .env        (Windows)
   cp .env.example .env          (Mac o Linux)
   ```
4. Completar el `.env` como se explica en la sección siguiente.

## Configuración del `.env`

El `.env` guarda datos privados y **no se sube al repositorio** (está en `.gitignore`).

| Variable | ¿Obligatoria? | Para qué sirve |
| --- | --- | --- |
| `ADMIN_USUARIO` | Sí, la primera vez | Nombre de usuario del primer administrador. |
| `ADMIN_CLAVE` | Sí, la primera vez | Contraseña del primer administrador (mínimo 8 caracteres). |
| `DB_MOTOR`, `DB_NOMBRE`, `SUPABASE_URL`, `SUPABASE_KEY` | No | Para una base de datos remota. Hoy el programa usa SQLite local y no las lee. |

Ejemplo (sin valores reales):
```
ADMIN_USUARIO=
ADMIN_CLAVE=
```

`ADMIN_USUARIO` y `ADMIN_CLAVE` solo se usan la primera vez que se ejecuta el programa,
cuando todavía no hay usuarios. Ninguna contraseña queda escrita en el código.

## Cómo ejecutar

```
python main.py
```

- La primera vez crea la base de datos `agencia.db` con todas las tablas y el primer
  administrador con los datos del `.env`.
- Pide usuario y contraseña (la contraseña no se ve al escribirla). Hay 3 intentos.
- Muestra un menú según el rol:

| Opción | Administrador | Agente |
| --- | --- | --- |
| 1. Hacer una reserva | Sí | Sí |
| 2. Registrar usuario | Sí | No |
| 3. Ver historial de reservas | Sí | No |
| 4. Ingresar destino | Sí | No |
| 5. Ingresar paquete | Sí | No |
| 0. Salir | Sí | Sí |

- **Ingresar destino:** pide nombre, descripción y precio (número entero, sin puntos).
- **Ingresar paquete:** muestra los destinos, pide cuáles incluir (números separados por
  coma), nombre, fechas en formato AAAA-MM-DD, cupos, valor y costos asociados.
- **Hacer una reserva:** muestra los paquetes con cupos y pide el número del paquete,
  el RUT del cliente y la cantidad de personas.
- **Cancelar:** dentro de una opción del menú se puede escribir `cancelar` en cualquier
  dato (menos en las contraseñas) para volver al menú sin guardar nada. Si un dato está
  mal, el programa lo vuelve a pedir.

> **[PENDIENTE]** registro de clientes: todavía no hay una opción para ingresar
> clientes, así que "Hacer una reserva" responde "No existe un cliente con ese RUT" y
> vuelve a pedirlo. Para salir, escribe `cancelar`.

## Cómo correr las pruebas

```
python -m unittest -v
```

Deben pasar 10 pruebas: 5 de inicio de sesión (`tests/test_login.py`) y 5 de reservas
(`tests/test_reservas.py`). Las pruebas crean su propia base temporal y no tocan `agencia.db`.

## Estructura de carpetas

```
viajes-aventura-erices-lagos-seguel/
├── main.py                 Menú de consola: inicio de sesión y opciones según el rol.
├── requirements.txt        Librerías que hay que instalar.
├── .env.example            Variables de configuración (sin valores).
├── db/
│   └── 01_esquema.sql      Tablas de la base de datos, según el modelo relacional.
├── dominio/                Clases del negocio (no saben nada de la base de datos).
│   ├── usuario.py          Usuario: nombre de usuario y rol.
│   ├── reserva.py          Reserva: fecha, estado, cantidad de personas, cliente y paquete.
│   ├── persona.py          Persona: clase base abstracta de clientes y agentes.
│   ├── destino.py          Destino: nombre, descripción y precio.
│   ├── paquete.py          PaqueteTuristico: fechas, cupos, precio y sus destinos.
│   └── cliente.py          [PENDIENTE]
├── infraestructura/        Lo que guarda y busca en la base de datos.
│   ├── conexion.py         Abre la base SQLite y crea las tablas.
│   ├── claves.py           Crea y revisa los hash bcrypt de las contraseñas.
│   ├── usuario_repositorio.py   Crear usuarios e iniciar sesión.
│   ├── reserva_repositorio.py   Reservas con control de cupos e historial.
│   ├── destino_repositorio.py   Crear, listar, modificar y eliminar destinos.
│   ├── paquete_repositorio.py   Crear, listar, modificar y eliminar paquetes con sus destinos.
│   ├── cliente_repositorio.py   [PENDIENTE]
│   └── persona_repositorio.py   [PENDIENTE]
├── tests/                  Pruebas automáticas.
├── docs/                   Documentación del proyecto (ver más abajo).
└── .vscode/settings.json   Hace que la terminal de VS Code lea el archivo .env.
```

Cómo se conectan: `main.py` usa los **repositorios** de `infraestructura/`, que leen y
guardan en la base de datos y devuelven objetos de `dominio/`.

## Seguridad

- **Contraseñas con bcrypt:** la contraseña nunca se guarda tal cual. En la base solo
  queda su hash (por ejemplo `$2b$12$...`), que no se puede volver a convertir en la
  clave. bcrypt agrega una "sal" al azar y es lento a propósito, para que nadie pueda
  probar millones de claves si roba la base de datos.
- **Mismo mensaje en errores de login:** si el usuario no existe o la clave está mala,
  se muestra el mismo mensaje ("Usuario o contraseña incorrectos."). Así un atacante no
  puede averiguar qué usuarios existen. Cuando el usuario no existe, igual se compara
  contra un hash falso, para que el programa tarde lo mismo.
- **Límite de intentos:** 3 intentos por ejecución.
- **Contraseña mínima:** 8 caracteres.
- **Consultas con `?`:** todas las consultas SQL usan parámetros, lo que evita la
  inyección SQL. Hay una prueba de eso.
- **Llaves foráneas activadas** (`PRAGMA foreign_keys = ON`): no se puede guardar una
  reserva de un cliente o paquete que no existe.
- **Cupos sin sobreventa:** la reserva revisa y descuenta los cupos en un solo paso,
  dentro de una transacción. Si algo falla, los cupos vuelven.
- **Validaciones de destinos y paquetes:** no se aceptan nombres vacíos, precios ni
  cupos negativos, fechas inexistentes, una fecha de término anterior a la de inicio,
  ni un paquete sin destinos. Un destino que está en un paquete no se puede eliminar.
- **Secretos fuera del repositorio:** el `.env` y los archivos `.db` están en `.gitignore`.

## Documentación

| Documento | Contenido |
| --- | --- |
| [01 Requerimientos](docs/01_requerimientos.md) | Requerimientos funcionales y no funcionales |
| [02 Casos de uso](docs/02_casos_de_uso.md) | Actores, diagrama y trazabilidad con los RF |
| [03 Backlog](docs/03_backlog.md) | Historias de usuario, responsables y sprints |
| [04 BPMN](docs/04_bpmn.md) | Proceso de negocio |
| [05 Clases](docs/05_clases.md) | Diagrama de clases |
| [06 Modelo relacional](docs/06_modelo.md) | Tablas, columnas y relaciones |
| [07 Carta Gantt](docs/07_carta_gantt.md) | Tareas, responsables y fechas hasta la entrega |

## Plan de sprints

El plan de trabajo, con responsables, fechas y estado de cada tarea, está en la
[carta Gantt](docs/07_carta_gantt.md).

## Qué hizo cada integrante (según los commits)

**Francisco Lagos** (cuentas `Francisco_Lagos` y `blanked003`)
- Creó el repositorio, el README inicial y la estructura de carpetas `dominio/` e `infraestructura/`.
- Requerimientos funcionales y no funcionales (`docs/01_requerimientos.md`).
- Casos de uso y backlog (`docs/02_casos_de_uso.md`, `docs/03_backlog.md`).
- Diagrama de clases (`docs/05_clases.md`) y modelo relacional (`docs/06_modelo.md`).
- Carta Gantt (`docs/07_carta_gantt.md`).
- Primera versión de `dominio/persona.py` y `.env.example`.

**Gino Erices** (cuenta `ginosonido99`)
- Diagrama de casos de uso.
- Diagrama BPMN (`docs/04_bpmn.md`).
- Gestión de destinos y paquetes turísticos (pasos 10 y 11): `destino.py`, `paquete.py`,
  `destino_repositorio.py`, `paquete_repositorio.py` y las opciones 4 y 5 de `main.py`.
- Ajustes al `.gitignore` y a la ruta de la imagen del diagrama de clases.

**Diego Seguel**
- Inicio de sesión con bcrypt (paso 9): `claves.py`, `usuario.py`, `usuario_repositorio.py` y `main.py`.
- Reservas con control de cupos (paso 12): `reserva.py` y `reserva_repositorio.py`.
- Base de datos según el modelo relacional: `db/01_esquema.sql`, `infraestructura/conexion.py` y `requirements.txt`.
- Pruebas automáticas (`tests/`).
- README para la entrega y corrección de `dominio/persona.py` (con permiso de Francisco).

**[PENDIENTE]** Registro de clientes (lo necesita la reserva).
