# Bitácora de IA

Registro de cómo usamos inteligencia artificial en el proyecto: qué le pedimos, qué
respondió y qué hicimos con eso (**aceptado**, **modificado** o **descartado**), y por qué.

Los commits no indican cuándo hubo ayuda de IA. Esta bitácora es donde lo declaramos.

## Herramientas usadas

| Integrante | Herramienta | Para qué |
| --- | --- | --- |
| Diego Seguel | Claude (Claude Code, en VS Code) | Borrador del código de los pasos 9 y 12, integración con el trabajo del grupo, README, revisión de las issues y corrección de documentos, revisión de validaciones e interfaz gráfica. |
| Gino Erices | Claude | Mejoras |
| Francisco Lagos | [completar] | [completar] |

---

## Diego Seguel

### 16/12: borrador de inicio de sesión (paso 9) y reservas (paso 12)

| Qué pedí | Qué respondió la IA | Decisión | Por qué |
| --- | --- | --- | --- |
| Un borrador de los pasos 9 y 12 a partir de las issues del profe. | Código de inicio de sesión con bcrypt, reservas con control de cupos, 9 pruebas, una `Persona` abstracta (paso 5) y la base de datos (pasos 6 y 8, de Gino). | **Aceptado** como punto de partida. | Lo revisé archivo por archivo antes de subirlo. |
| Integrarlo al repo sin pisar el trabajo de mis compañeros. | Comparó cada archivo con el repo y me preguntó antes de reemplazar archivos de otros. | **Aceptado.** | Varios archivos eran de Francisco y Gino. |
| Guardar las contraseñas. | Hash con bcrypt; en la base solo queda `$2b$12$...`. | **Aceptado.** | Si roban la base, no se pueden leer las claves (RNF-002). |
| Mensaje cuando falla el inicio de sesión. | El mismo mensaje si el usuario no existe o si la clave está mala, y comparar contra un hash falso para que tarde lo mismo. | **Aceptado.** | Así nadie puede averiguar qué usuarios existen. |
| Evitar vender un cupo dos veces. | `UPDATE ... SET cupos = cupos - ? WHERE ... AND cupos >= ?` dentro de un `with conexion:`. | **Aceptado.** | La base revisa y descuenta en un solo paso; si algo falla, el cupo vuelve (rollback). |
| Dónde dejar la clave del primer administrador. | En el `.env`, que no se sube al repositorio. | **Aceptado.** | Ninguna contraseña queda escrita en el código (RNF-001). |
| Subir la base de datos de Gino (`requirements.txt`, esquema y conexión). | Proponía subirla junto con mi parte. | **Modificado:** al principio la dejé solo en mi PC y la subí al día siguiente. | Era el paso de Gino y quería conversarlo antes. |
| Un archivo con explicaciones simples para el grupo. | Lo creó y lo subía con cada commit. | **Modificado:** lo saqué del repo y quedó solo en mi PC. | No quería llenar el repo de archivos que el grupo no pidió. |

Antes de subir, probé el inicio de sesión a mano: datos correctos, clave mala y usuario
inexistente.

### 17/12: ajustar mi código al modelo relacional del grupo

| Qué pedí | Qué respondió la IA | Decisión | Por qué |
| --- | --- | --- | --- |
| Revisar que mis tablas y columnas coincidieran con `docs/06_modelo.md` (de Francisco). | Encontró diferencias: nombres de tablas y columnas, `usuario` sin nombre ni correo, y reserva con cantidad de personas. | **Aceptado.** | Mi borrador no seguía el modelo del grupo. |
| Ajustar el código al modelo. | Esquema con los nombres del modelo (`usu_usuario`, `paq_cupos`, `res_cantidad_personas`...), y la reserva descuenta tantos cupos como personas. | **Aceptado.** | El modelo del grupo manda sobre mi borrador. |
| Que `Usuario` herede de `Persona`, como venía en el borrador. | Mostró que en el diagrama del grupo `Usuario` no hereda de `Persona`. | **Modificado:** `Usuario` quedó como clase independiente. | Seguí el diagrama del grupo; además, así mi código no dependía de `persona.py`. |
| `usuario.adv_id`, que en el modelo es obligatorio. | Preguntó si el administrador debía tener un agente de ventas. | **Modificado:** lo dejé opcional. | El administrador no es un agente de ventas. Quedó anotado en `docs/06_modelo.md`. |
| Los cambios del borrador a `persona.py`, `cliente.py` y el diagrama de clases en Mermaid. | Chocaban con el diseño de Francisco (Persona con rut, apellido y teléfono) y con su diagrama. | **Descartado:** se revirtieron con `git revert`. | No eran mi parte y contradecían el diseño del grupo. |

### 17/12: README, revisión de las issues y corrección de documentos

| Qué pedí | Qué respondió la IA | Decisión | Por qué |
| --- | --- | --- | --- |
| Un README para la entrega, sin inventar comandos ni archivos. | README con instalación, `.env`, ejecución, pruebas, estructura, seguridad y aportes. Marcó como [PENDIENTE] lo que no estaba en el repo. | **Aceptado**, después de revisarlo. | Lo actualizamos tres veces, a medida que Gino y Francisco subían sus partes. |
| Describir la opción `cancelar` que agregó Gino. | Al revisar el código, corrigió su propio texto: `cancelar` no funciona al escribir contraseñas. | **Modificado.** | El README no debía prometer algo que el programa no hace. |
| Corregir `persona.py`, que tenía un error y no dejaba importar la clase. | Completó las propiedades `rut` y `nombre` y dejó `Persona` abstracta con `describir()`, manteniendo el diseño de Francisco. | **Aceptado**, con permiso de Francisco. | Era su archivo; solo se completó lo que estaba a medio escribir. |
| Revisar las 13 issues contra el repo. | Una lista de lo que faltaba: `calcular_costo()`, la clase `AgenteDeViaje`, los RNF que me pidió el profe, la trazabilidad, el backlog, la carta Gantt y criterios que no se podían comprobar. | **Aceptado.** | Con acuerdo del grupo, corregimos todo. |
| Agregar `calcular_costo()` y `AgenteDeViaje`. | El método suma los precios de los destinos ($100.000 + $150.000 = $250.000), y la clase hereda de `Persona`. Con 4 pruebas nuevas (26 en total). | **Aceptado.** | Lo pedían la issue #11 y el diagrama de clases. |
| Completar los RNF (#1). | RNF-006 Arquitectura, RNF-007 Usabilidad y RNF-008 Validación, cada uno con cómo se verifica. | **Aceptado.** | El profe me los pidió en la issue #1. |
| Corregir RNF-001, que hablaba de "encriptación". | Explicó que bcrypt no encripta, sino que genera un hash, y propuso que RNF-001 tratara de no dejar claves en el código ni en el repo. | **Aceptado.** | El criterio anterior no se podía comprobar. |
| Corregir criterios vagos (RF-001, RF-007, RF-008, RF-010 y RF-011). | Criterios concretos, basados en lo que el programa hace y en las pruebas. | **Aceptado.** | La issue #1 pide criterios que se puedan comprobar. |
| Separar los RF que tienen varias acciones (RF-002, RF-003, RF-005 y RF-006). | Advirtió que cambiaría la numeración y rompería la trazabilidad y el backlog. | **Descartado.** | El profe ya había dado por lista la issue #1. |
| Hacer pruebas de seguridad e intentar que el programa se caiga. | Probó inyección SQL, textos y números extremos, fechas imposibles, 10 reservas al mismo tiempo por el último cupo y el tiempo del login. Encontró 3 caídas: una clave de más de 72 bytes en el login (límite de bcrypt), un `ADMIN_CLAVE` inválido en el `.env`, y Ctrl+C o Ctrl+Z. | **Aceptado:** se corrigieron las 3, con 2 pruebas nuevas (28 en total). | La de la clave larga dejaba a cualquiera cerrar el programa desde el login, sin tener cuenta. |
| Nota sobre el diagrama de clases. | Una tabla con cada clase y su archivo, por qué `Usuario` no hereda de `Persona`, y dónde quedó cada método del diagrama. | **Aceptado.** | El diagrama (imagen de Francisco) no muestra `CostoAsociado` ni dice dónde están los métodos. |

### 17/12: revisión de validaciones

| Qué pedí | Qué respondió la IA | Decisión | Por qué |
| --- | --- | --- | --- |
| Revisar las validaciones de todo el código. | Encontró 9 datos sin sentido que se aceptaban; el más grave: **el mismo cliente se podía registrar dos veces con un cero adelante en el RUT**. También nombres como "123", usuarios `admin` y `ADMIN`, claves `12345678` y destinos repetidos. | **Aceptado**, con la condición de no romper los datos existentes: las reglas se revisan solo al crear o modificar. 16 pruebas nuevas, incluidas pruebas con datos antiguos. | Las reglas quedaron en el dominio y los repositorios, así protegen la consola y la ventana a la vez. |

### 17/12: interfaz gráfica (Tkinter)

| Qué pedí | Qué respondió la IA | Decisión | Por qué |
| --- | --- | --- | --- |
| Saber si el profe pedía interfaz gráfica. | Revisó las 13 issues y ninguna la pedía; con las láminas de la clase vimos que la lámina 11 muestra un "Mockup de la aplicación en Python GUI". | **Aceptado:** hacerla. | Mejor tenerla que no; la consola se mantiene igual. |
| Una interfaz intuitiva ("los usuarios se equivocan") y distinta a las de otros grupos. | Interfaz en Tkinter: reserva en 4 pasos con resumen, pase de reserva, validación mientras se escribe, calendario, "Deshacer", Ctrl+K y tema claro/oscuro. Se basó en heurísticas de usabilidad conocidas (prevenir errores, mostrar el estado del sistema). | **Aceptado**, después de revisar capturas de cada pantalla. | Cumple el mockup y no deja ingresar datos imposibles. |
| Usar librerías más vistosas (como CustomTkinter). | Recomendó Tkinter, que viene con Python. | **Descartado** usar librerías externas. | En el PC del profe tiene que funcionar sin instalar nada nuevo. |
| Que la interfaz validara por su cuenta. | La hizo usar las mismas funciones de `dominio/` y los mismos repositorios que la consola, sin SQL propio. | **Aceptado.** | Las reglas quedan en un solo lugar y las pruebas anteriores siguen sirviendo. |
| Trabajar sin romper lo del grupo. | Todo en archivos nuevos (`interfaz.py`, `gui/`, `tests/test_interfaz.py`), sin tocar los existentes, primero solo en mi PC y después en una rama aparte. | **Aceptado.** | Gino y Francisco seguían trabajando en `main`. |
| Intentar romper la interfaz. | 20 ataques: entradas absurdas, doble clic, dos ventanas a la vez, base ocupada, 2.000 paquetes. Encontró 9 problemas; el más grave: **apretar "Confirmar" dos veces guardaba dos reservas**. También pantallas de hasta 21 s con muchos datos y textos cortados con el zoom de Windows al 150 %. | **Aceptado:** se corrigieron todos, con 11 pruebas de la interfaz. | Sin probarlo así, esos errores habrían llegado a la entrega. |

### Lo que aprendí revisando a la IA
- **Que algo se vea bien no significa que funcione bien.** La interfaz se veía terminada,
  pero recién al atacarla apareció que un doble clic guardaba dos reservas.
- **La IA no conoce las decisiones del grupo.** Su borrador seguía las issues del profe,
  pero no el modelo ni el diagrama que hicimos nosotros. Hubo que compararlo y ajustarlo.
- **Hay que revisar lo que escribe, incluso la documentación.** Por ejemplo, el README
  decía que `cancelar` funcionaba en todos los datos, y no era así con las contraseñas.
- **Pedirle que pregunte antes de tocar archivos de otros** evitó pisar el trabajo de
  Francisco y Gino.
- **Lo pude explicar y probar yo:** corrí las pruebas, probé el programa a mano y revisé
  cada cambio antes de cada commit.

---

## Gino Erices

| Fecha | Qué pedí | Qué respondió la IA | Decisión (aceptado / modificado / descartado) | Por qué |
| --- | --- | --- | --- | --- |
| 17/12 | Arreglar `ingresar_destino`, `ingresar_paquete` y `menu`. | Corrigió la lista que se sobrescribía, los precios que se unían como texto y las variables usadas antes de existir. Guardaba los datos en listas. | **Modificado:** las listas se reemplazaron después por repositorios. | Las listas se borraban al cerrar el programa, y RNF-004 pide que los datos se mantengan. |
| 17/12 | Resolver el `TypeError` de `menu()`. | Explicó que faltaba pasar `destinos` y `paquetes` en la llamada. | **Aceptado.** | La función pedía 5 datos y se le pasaban 3. |
| 17/12 | Cómo completar los repositorios de destino y paquete. | Escribió `destino.py`, `paquete.py`, sus dos repositorios y los cambios de `main.py`. | **Aceptado.** | Seguía el estilo de los repositorios del grupo y guardaba en la base de datos. |
| 17/12 | Resolver el `ImportError` de `DestinoRepositorio`. | Encontró que cuatro archivos seguían vacíos y guardó el código en ellos. | **Aceptado.** | El código estaba bien, pero no había quedado guardado en el disco. |
| 17/12 | Que los errores aparezcan en seguida y se pida el dato de nuevo. | Validación dato por dato y la opción `cancelar`. | **Aceptado.** | Antes los errores aparecían al final y había que empezar de nuevo. |
| 17/12 | Su opinión sobre qué le faltaba o sobraba al código, sin modificarlo. | Una lista por prioridad: clientes, ventas, modificar y eliminar, costos asociados, opciones del agente, paquetes vencidos y pruebas. | **Aceptado.** | Sin clientes registrados no se podía hacer ninguna reserva. |
| 17/12 | Programar todo lo de esa lista. | Clientes, ventas con recibo, costos asociados, anulación de reservas, eliminación reversible, `entrada.py`, `pantallas.py` y 12 pruebas nuevas. También cambió tablas y eliminó `persona_repositorio.py`, que estaba vacío. | **Aceptado.** | Cubría requerimientos y casos de uso pendientes. Pasaron las 22 pruebas. |
| 17/12 | Resolver el `git pull` y el `git push` rechazados. | Revisó que solo chocaba el README y propuso `git pull --no-rebase --no-edit -X ours`. | **Aceptado.** | El README nuevo ya incluía lo que explicaba el cambio de Diego. |

### Lo que aprendí revisando a la IA
- Siempre hay que revisar lo que hace la IA, aun que funcione de manera correcta, tal vez hace lo que uno le pide pero el proceso no es como uno lo quiere.
- Pude hacer todas la pruebas y buscar mejoras para el proyecto.
- Hay que pedirle especificamente que modificar, de que manera, con que complejidad, hasta donde llegar y que no hacer.
- Sin duda una herramienta increible. Lol

---


## Francisco Lagos

| Fecha | Qué pedí | Qué respondió la IA | Decisión (aceptado / modificado / descartado) | Por qué |
| --- | --- | --- | --- | --- |
| [completar] | | | | |

### Lo que aprendí revisando a la IA
- [completar]
