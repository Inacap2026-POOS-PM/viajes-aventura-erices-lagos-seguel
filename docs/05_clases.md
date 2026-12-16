# Clases
Este documento contiene el diagrama de clases de la agencia de viajes. Los nombres
de las clases son los mismos que los archivos de la carpeta `dominio/`.

# Diagrama

```mermaid
classDiagram
    class Persona {
        <<abstract>>
        +nombre
        +correo
        +describir()* str
    }
    class Usuario {
        +usuario
        +rol
        +es_administrador() bool
        +describir() str
    }
    class Cliente {
        +rut
        +describir() str
    }
    class Destino {
        +nombre
        +pais
        +descripcion
        +precio
    }
    class Paquete {
        +nombre
        +fecha_inicio
        +fecha_fin
        +cupos
        +destinos
        +calcular_costo() int
    }
    class Reserva {
        +fecha
        +estado
        +cliente
        +paquete
    }

    Persona <|-- Usuario
    Persona <|-- Cliente
    Paquete "1" o-- "1..*" Destino : agrupa
    Cliente "1" --> "0..*" Reserva : realiza
    Reserva "0..*" --> "1" Paquete : de
```

## Decisiones
- **Herencia:** `Usuario` y `Cliente` heredan de `Persona`, que es abstracta y guarda lo
  que tienen en común (nombre y correo).
- **Polimorfismo:** cada clase hija implementa `describir()` a su manera.
- **Agregación:** un `Paquete` agrupa uno o más `Destino`, pero un destino existe aunque
  el paquete se elimine. En la base de datos esto es la tabla `paquete_destino`.
- **Cardinalidad:** un cliente puede tener muchas reservas y cada reserva es de un solo paquete.
- **Contraseña:** `Usuario` no guarda la contraseña; en la base de datos solo queda su hash bcrypt.

## Diagrama anterior (imagen)
![Diagrama de Clases](image/05_clases.png)
