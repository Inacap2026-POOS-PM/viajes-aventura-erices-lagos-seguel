# Viajes Aventura

> [!NOTE]
> **Estás en la rama `interfaz-grafica`: la versión con interfaz gráfica (ventanas).**
>
> Tiene todo lo de `main` (la aplicación de consola, `python main.py`) **más** las ventanas:
> `python interfaz.py`. Las dos usan las mismas clases, la misma base de datos y las mismas
> validaciones, así que lo que se guarda en una se ve en la otra.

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

1. Clonar **esta rama** (`-b interfaz-grafica`) y entrar a la carpeta:
   ```
   git clone -b interfaz-grafica https://github.com/Inacap2026-POOS-PM/viajes-aventura-erices-lagos-seguel.git
   cd viajes-aventura-erices-lagos-seguel
   ```
   > Sin `-b interfaz-grafica` se descarga `main`, que no trae la interfaz gráfica. Si ya
   > está clonado, basta con `git fetch` y `git switch interfaz-grafica`. Para comprobar en
   > qué rama estás: `git branch` (la rama actual aparece con `*`).
   >
   > Sin git: en GitHub, elegir la rama `interfaz-grafica` en el botón de ramas → botón verde
   > **Code** → **Download ZIP**.
2. Instalar las librerías:
   ```
   pip install -r requirements.txt
   ```
   > Si Windows responde que `pip` *no se reconoce como un comando*, usa
   > `py -m pip install -r requirements.txt` (o `python -m pip install -r requirements.txt`).
3. Crear el archivo `.env` a partir del ejemplo (en la terminal, dentro de la carpeta del
   proyecto; `copy` funciona en CMD y en PowerShell):
   ```
   copy .env.example .env        (Windows)
   cp .env.example .env          (Mac o Linux)
   ```
4. Completar el `.env` como se explica en la sección siguiente y **guardar el archivo**.

## Configuración del `.env`

El `.env` guarda datos privados y **no se sube al repositorio** (está en `.gitignore`).

> [!TIP]
> **El `.env` no hay que "activarlo".** El programa lo lee solo cada vez que se ejecuta
> `python main.py` (o `python interfaz.py`), gracias a la librería `python-dotenv`. Basta con que:
> 1. **Se llame exactamente `.env`**, sin nada después. Si se crea con el Bloc de notas,
>    Windows suele guardarlo como `.env.txt` (y esconde el `.txt`) y el programa **no lo
>    encuentra**. Por eso es mejor crearlo con el comando `copy` del paso 3 y editarlo en
>    VS Code. Para revisarlo, en la terminal: `dir /a` (CMD) o `Get-ChildItem -Force`
>    (PowerShell) debe mostrar `.env`, no `.env.txt`.
> 2. **Esté en la carpeta principal del proyecto**, junto a `main.py` (no dentro de `docs/`
>    ni de otra carpeta).
> 3. **Esté guardado** (en VS Code, un punto en la pestaña significa que falta guardar).
>
> No hay que confundirlo con un *entorno virtual* (`venv`), que sí se activa. Este proyecto
> **no necesita** entorno virtual. Si alguien usa uno, debe activarlo antes del paso 2 y cada
> vez que abra una terminal nueva: `.venv\Scripts\activate` (Windows) o
> `source .venv/bin/activate` (Mac o Linux). Si PowerShell dice que la ejecución de scripts
> está deshabilitada, antes de activarlo se escribe
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` (solo vale para esa terminal).

| Variable | ¿Obligatoria? | Para qué sirve |
| --- | --- | --- |
| `ADMIN_USUARIO` | Sí, la primera vez | Nombre de usuario del primer administrador (3 a 50 caracteres, sin espacios ni tildes). |
| `ADMIN_CLAVE` | Sí, la primera vez | Contraseña del primer administrador (mínimo 8 caracteres, con letras y números). |
| `DB_MOTOR`, `DB_NOMBRE`, `SUPABASE_URL`, `SUPABASE_KEY` | No | Para una base de datos remota. Hoy el programa usa SQLite local y no las lee. |

Cómo se llenan: después del `=`, sin comillas y sin espacios. Por ejemplo, el usuario
`admin` se escribe `ADMIN_USUARIO=admin`. La clave se escribe igual, y debe tener letras y
números (cada uno elige la suya; no se escribe en ningún otro lado):
```
ADMIN_USUARIO=admin
ADMIN_CLAVE=
```

`ADMIN_USUARIO` y `ADMIN_CLAVE` solo se usan la primera vez que se ejecuta el programa,
cuando todavía no hay usuarios. Ninguna contraseña queda escrita en el código.

**Problemas comunes:**

| Mensaje o situación | Qué pasa | Solución |
| --- | --- | --- |
| *"No hay usuarios todavía. Completa ADMIN_USUARIO y ADMIN_CLAVE en el .env"* | El programa no encontró el `.env` o está vacío. | Revisa los 3 puntos del recuadro de arriba (nombre exacto, carpeta y guardado). |
| *"ADMIN_USUARIO o ADMIN_CLAVE del .env no sirven: ..."* | Los datos no cumplen las reglas (el mensaje dice cuál). | Corrige ese dato en el `.env`, guarda y vuelve a ejecutar. |
| Cambié el `.env` y no pasa nada | El `.env` solo se usa cuando la base está vacía; si `agencia.db` ya tiene usuarios, se ignora. | Entra con el usuario que ya existe. Para partir de cero, borra `agencia.db` (**se pierden todos los datos guardados**) y ejecuta de nuevo. |
| *"Usuario o contraseña incorrectos."* con los datos del `.env` | La base se creó antes con otros datos. | Igual que el caso anterior. |

## Cómo ejecutar

En esta rama el programa se puede usar de dos formas. Las dos usan la misma base de datos
y los mismos usuarios, así que lo que se guarda en una se ve en la otra:

| Versión | Comando |
| --- | --- |
| **Ventanas (interfaz gráfica)** | `python interfaz.py` (ver [Interfaz gráfica](#interfaz-gráfica-ventanas)) |
| Consola (menú de texto) | `python main.py` |

Lo que sigue explica la consola; la interfaz gráfica tiene las mismas opciones, en ventanas.

### Consola

```
python main.py
```

- La primera vez crea la base de datos `agencia.db` con todas las tablas y el primer
  administrador con los datos del `.env`.
- Pide usuario y contraseña (la contraseña no se ve al escribirla). Hay 3 intentos.
- Muestra un menú según el rol:

| Opción | Administrador | Agente |
| --- | --- | --- |
| 1. Consultar paquetes y destinos | Sí | Sí |
| 2. Registrar cliente | Sí | Sí |
| 3. Hacer una reserva | Sí | Sí |
| 4. Anular una reserva | Sí | Sí |
| 5. Registrar una venta | Sí | Sí |
| 6. Administrar destinos | Sí | No |
| 7. Administrar paquetes | Sí | No |
| 8. Administrar costos asociados | Sí | No |
| 9. Ver historial de reservas | Sí | No |
| 10. Registrar usuario | Sí | No |
| 0. Salir | Sí | Sí |

Orden para probarlo desde cero: destino (6), paquete (7), costos (8, opcional),
cliente (2), reserva (3) y venta (5).

- **Datos incorrectos:** se avisa el error en seguida y se pide el mismo dato de nuevo.
  Con `cancelar` se vuelve al menú sin guardar.
- **Destinos, paquetes y costos:** se pueden ver, ingresar, modificar, eliminar y
  recuperar. Eliminar solo los oculta, por eso es reversible.
- **Precio del paquete:** es por persona y de al menos $1. Se sugiere la suma de los precios de sus
  destinos, y el administrador puede aceptarla o escribir otro valor.
- **Costos asociados:** son extras opcionales de un paquete, por persona. El cliente
  elige cuáles quiere al momento de la venta.
- **Reserva:** solo muestra paquetes activos, con cupos y que no han empezado. Puede estar
  `confirmada`, `anulada` (los cupos vuelven al paquete) o `vendida`.
- **Venta:** se hace sobre una reserva confirmada, calcula el total y muestra el recibo.

### Interfaz gráfica (ventanas)

```
python interfaz.py
```

Hace lo mismo que el menú de consola, pero con ventanas (Tkinter, que viene con Python: no
hay que instalar nada más). Usa la misma base `agencia.db`, las mismas clases y los mismos
repositorios, así que lo que se guarda en una versión se ve en la otra.

- **Nueva reserva paso a paso:** paquete, cliente, pasajeros y confirmar, con el total a la
  vista. Si el cliente no existe, se registra ahí mismo. Al confirmar se muestra un "pase".
- **Validación mientras se escribe:** los campos de números no aceptan letras, las fechas se
  eligen en un calendario y cada dato muestra ✓ o el error en palabras simples.
- **Eliminar se puede deshacer** desde el aviso que aparece, o recuperar después.
- **Ctrl+K** busca cualquier acción; hay tema oscuro y claro.
- **Seguridad:** mismo login con bcrypt; tras 3 intentos fallidos se bloquea 30 segundos; un
  agente no ve las pantallas de administrador; la sesión se cierra sola tras 10 minutos sin uso.

## Cómo correr las pruebas

```
python -m unittest -v
```

Deben pasar 55 pruebas: 7 de inicio de sesión (`tests/test_login.py`), 5 de reservas
(`tests/test_reservas.py`), 12 de clientes, destinos, paquetes, costos, anulaciones y
ventas (`tests/test_agencia.py`), 4 de las clases del diagrama (`tests/test_clases.py`),
16 de validación de datos (`tests/test_validaciones.py`) y 11 de la interfaz gráfica
(`tests/test_interfaz.py`; abren la ventana escondida).
Usan su propia base temporal y no tocan `agencia.db`.

## Estructura de carpetas

```
viajes-aventura-erices-lagos-seguel/
├── main.py                 Inicio de sesión y menú principal según el rol.
├── interfaz.py             Abre la interfaz gráfica (python interfaz.py).
├── gui/                    Interfaz gráfica con Tkinter (no escribe SQL: usa los repositorios).
│   ├── ventana.py          Login, menú lateral, Ctrl+K, tema y cierre por inactividad.
│   ├── vistas_agencia.py   Inicio, catálogo, nueva reserva, reservas y ventas, clientes.
│   ├── vistas_admin.py     Destinos, paquetes, costos asociados y usuarios.
│   ├── componentes.py      Campos que se validan solos, calendario, avisos, pase de reserva.
│   └── estilo.py           Colores de los dos temas y formatos ($1.234.567, 12/03/2027).
├── pantallas.py            Una función por cada opción del menú.
├── entrada.py              Pide datos por consola y los valida (texto, número, fecha...).
├── requirements.txt        Librerías que hay que instalar.
├── .env.example            Variables de configuración (sin valores).
├── db/
│   └── 01_esquema.sql      Tablas de la base de datos, según el modelo relacional.
├── dominio/                Clases del negocio (no saben nada de la base de datos).
│   ├── usuario.py          Usuario: nombre de usuario y rol.
│   ├── reserva.py          Reserva: fecha, estado, cantidad de personas, cliente y paquete.
│   ├── persona.py          Persona: clase base abstracta de clientes y agentes.
│   ├── destino.py          Destino: nombre, descripción y precio.
│   ├── paquete.py          PaqueteTuristico: fechas, cupos, precio, sus destinos y calcular_costo().
│   ├── agente.py           AgenteDeViaje: hereda de Persona (la gestión de agentes no se programó).
│   ├── cliente.py          Cliente: hereda de Persona y valida RUT, correo y teléfono.
│   ├── validaciones.py     Reglas de textos y números (largos, caracteres, nombres repetidos).
│   ├── costo.py            CostoAsociado: extra opcional de un paquete.
│   └── venta.py            Venta y DetalleVenta: total y recibo.
├── infraestructura/        Lo que guarda y busca en la base de datos.
│   ├── conexion.py         Abre la base SQLite y crea las tablas.
│   ├── claves.py           Crea y revisa los hash bcrypt de las contraseñas.
│   ├── usuario_repositorio.py   Crear usuarios e iniciar sesión.
│   ├── reserva_repositorio.py   Reservas con control de cupos, anulación e historial.
│   ├── destino_repositorio.py   Crear, listar, modificar, ocultar y recuperar destinos.
│   ├── paquete_repositorio.py   Lo mismo para los paquetes y sus destinos.
│   ├── costo_repositorio.py     Lo mismo para los costos asociados.
│   ├── cliente_repositorio.py   Registrar clientes y buscarlos por RUT.
│   └── venta_repositorio.py     Registrar ventas con su detalle.
├── tests/                  Pruebas automáticas.
├── docs/                   Documentación del proyecto (ver más abajo).
└── .vscode/settings.json   Hace que la terminal de VS Code lea el archivo .env.
```

Cómo se conectan: `main.py` muestra el menú y llama a `pantallas.py`, que pide los datos con
`entrada.py` y usa los **repositorios** de `infraestructura/`. Estos leen y guardan en la base
de datos y devuelven objetos de `dominio/`.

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
- **Largo de la contraseña:** mínimo 8 caracteres, con letras y números, y máximo 72 bytes
  (el límite de bcrypt; una letra con tilde o ñ ocupa 2). Una clave más larga en el login
  da el mismo mensaje de error de siempre, sin cerrar el programa.
- **Cierre ordenado:** con Ctrl+C o Ctrl+Z el programa muestra "Programa cerrado." en vez
  de un error técnico, y un `ADMIN_CLAVE` inválido en el `.env` muestra qué corregir.
- **Consultas con `?`:** todas las consultas SQL usan parámetros, lo que evita la
  inyección SQL. Hay una prueba de eso.
- **Llaves foráneas activadas** (`PRAGMA foreign_keys = ON`): no se puede guardar una
  reserva de un cliente o paquete que no existe.
- **Cupos sin sobreventa:** la reserva revisa y descuenta los cupos en un solo paso,
  dentro de una transacción. Si algo falla, los cupos vuelven.
- **Ventas completas o nada:** la venta, su detalle y el cambio de estado de la reserva se
  guardan juntos. Una reserva no se puede vender dos veces.
- **Validación de clientes:** se revisa el dígito verificador del RUT, el correo y el
  teléfono, y no se aceptan RUT repetidos. El RUT se guarda sin ceros adelante
  (`01234567-4` y `1234567-4` son el mismo cliente) y el nombre y el apellido solo
  aceptan letras, espacios, guion y apóstrofo (no "123" ni "!!!").
- **Validaciones de destinos y paquetes:** no se aceptan nombres vacíos ni repetidos
  (`Chiloé` y `chiloe` son el mismo destino), precios ni cupos negativos, un paquete a $0,
  fechas inexistentes, un paquete que empieza en el pasado, una fecha de término anterior
  a la de inicio, ni un paquete sin destinos o con destinos eliminados. Un destino que
  está en un paquete activo no se puede eliminar.
- **Validación de usuarios:** el nombre de usuario no lleva espacios ni tildes y no se
  repite aunque cambien las mayúsculas (si existe `admin`, no se puede crear `ADMIN`).
- **Textos limpios ("nunca confiar en el usuario"):** no se aceptan caracteres invisibles
  y cada texto respeta el largo máximo del modelo de datos. Todas estas reglas están en
  `dominio/` y en los repositorios, así que valen igual para la consola y para la ventana.
  Se revisan al crear o modificar: los datos guardados antes se siguen leyendo igual.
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
| [08 Bitácora de IA](docs/08_bitacora_ia.md) | Qué se le pidió a la IA y qué se aceptó, modificó o descartó |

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
  `destino_repositorio.py` y `paquete_repositorio.py`.
- Clientes, ventas, costos asociados y anulación de reservas: `cliente.py`, `venta.py`,
  `costo.py` y sus repositorios.
- Modificar, eliminar (ocultar) y recuperar destinos, paquetes y costos.
- Menú completo en `pantallas.py` y `entrada.py`, y las pruebas de `tests/test_agencia.py`.
- Ajustes al `.gitignore` y a la ruta de la imagen del diagrama de clases.

**Diego Seguel**
- Inicio de sesión con bcrypt (paso 9): `claves.py`, `usuario.py`, `usuario_repositorio.py` y `main.py`.
- Reservas con control de cupos (paso 12): `reserva.py` y `reserva_repositorio.py`.
- Base de datos según el modelo relacional: `db/01_esquema.sql`, `infraestructura/conexion.py` y `requirements.txt`.
- Pruebas automáticas (`tests/`), incluida la revisión de validaciones (`dominio/validaciones.py`).
- README para la entrega y corrección de `dominio/persona.py` (con permiso de Francisco).
- `calcular_costo()` de los paquetes y la clase `AgenteDeViaje` del diagrama.
- Con acuerdo del grupo, corrección final de documentos: RNF de arquitectura, usabilidad y
  validación, trazabilidad de casos de uso, backlog, título del BPMN y carta Gantt.
- Interfaz gráfica con Tkinter (`interfaz.py` y `gui/`), según el mockup de la clase, con sus
  pruebas (`tests/test_interfaz.py`).
