# Diagramas UML de DevTrack

Los diagramas están en sintaxis **Mermaid**, que GitHub dibuja automáticamente.

## 1. Arquitectura en capas

```mermaid
flowchart TD
    P["Presentación<br/>Interfaz gráfica (tkinter) · Consola (rich)"] --> S["Servicio<br/>ServicioProyectos"]
    S --> C["Creacionales<br/>Singleton · Builder"]
    S --> E["Estructurales<br/>Adapter · Decorator"]
    S --> B["Comportamiento<br/>Command · Chain of Responsibility"]
    C --> D["Dominio<br/>Proyecto · Tarea · Hito · Usuario"]
    E --> D
    B --> D
```

## 2. Diagrama de clases

```mermaid
classDiagram
    class Proyecto {
        +nombre: str
        +cliente: str
        +presupuesto: float
        +agregar_tarea(t)
        +quitar_tarea(id) Tarea
        +buscar_tarea(id) Tarea
        +buscar_hito(nombre) Hito
        +tareas_de_hito(hito) list
    }
    class Tarea {
        +titulo: str
        +estado: EstadoTarea
        +id: int
    }
    class Hito {
        +nombre: str
        +fecha_limite: date
        +estado: EstadoHito
        +tareas_ids: list
        +historial_aprobacion: list
    }
    class Usuario {
        +nombre: str
        +rol: Rol
    }
    Proyecto "1" o-- "*" Tarea
    Proyecto "1" o-- "*" Hito
    Hito ..> Tarea : tareas_ids
    Tarea --> Usuario : responsable

    class ConfiguracionSistema {
        <<Singleton>>
        +obtener(clave, por_defecto)
    }
    class ConstructorProyecto {
        <<interface>>
    }
    class ProyectoBuilder
    class DirectorProyecto
    ConstructorProyecto <|.. ProyectoBuilder
    DirectorProyecto --> ConstructorProyecto
    ProyectoBuilder ..> Proyecto : build()

    class VistaProyecto {
        <<interface>>
    }
    class AdaptadorDesarrollador
    class AdaptadorQA
    class AdaptadorCliente
    VistaProyecto <|.. AdaptadorDesarrollador
    VistaProyecto <|.. AdaptadorQA
    VistaProyecto <|.. AdaptadorCliente
    AdaptadorDesarrollador ..> Proyecto
    AdaptadorQA ..> Proyecto
    AdaptadorCliente ..> Proyecto

    class Notificador {
        <<interface>>
        +enviar(mensaje)
    }
    class NotificadorInApp
    class NotificadorDecorador
    class EmailDecorador
    class SMSDecorador
    Notificador <|.. NotificadorInApp
    Notificador <|.. NotificadorDecorador
    NotificadorDecorador <|-- EmailDecorador
    NotificadorDecorador <|-- SMSDecorador
    NotificadorDecorador o-- Notificador

    class Comando {
        <<interface>>
        +ejecutar() str
        +deshacer() str
    }
    class CrearTareaComando
    class MoverTareaComando
    class EliminarTareaComando
    class GestorComandos {
        +auditoria: list
        +ejecutar(comando) str
        +deshacer() str
        +rehacer() str
    }
    Comando <|.. CrearTareaComando
    Comando <|.. MoverTareaComando
    Comando <|.. EliminarTareaComando
    GestorComandos o-- Comando
    CrearTareaComando --> Proyecto : receptor
    MoverTareaComando --> Proyecto : receptor
    EliminarTareaComando --> Proyecto : receptor

    class ManejadorAprobacion {
        <<abstract>>
        +rol: str
        +establecer_siguiente(m) ManejadorAprobacion
        +manejar(solicitud) bool
        +evaluar(solicitud)* tuple
    }
    class LiderTecnicoAprobador
    class GerenteAprobador
    class ClienteAprobador
    ManejadorAprobacion <|-- LiderTecnicoAprobador
    ManejadorAprobacion <|-- GerenteAprobador
    ManejadorAprobacion <|-- ClienteAprobador
    ManejadorAprobacion --> ManejadorAprobacion : siguiente
    GerenteAprobador ..> ConfiguracionSistema

    class ServicioProyectos
    ServicioProyectos --> GestorComandos
    ServicioProyectos --> ManejadorAprobacion
    ServicioProyectos --> Notificador
    ServicioProyectos --> VistaProyecto
    ServicioProyectos --> ProyectoBuilder
    ServicioProyectos --> ConfiguracionSistema
    ServicioProyectos --> Proyecto
```

## 3. Secuencia 1 — Mover una tarea a revisión

```mermaid
sequenceDiagram
    actor U as Usuario
    participant UI as Interfaz
    participant S as ServicioProyectos
    participant G as GestorComandos
    participant M as MoverTareaComando
    participant P as Proyecto
    participant N as Notificador (decoradores)
    U->>UI: Mover tarea a "En revisión"
    UI->>S: mover_tarea(usuario, tarea_id, estado)
    S->>S: verificar permiso
    S->>G: ejecutar(MoverTareaComando)
    G->>M: ejecutar()
    M->>P: buscar_tarea(id)
    P-->>M: tarea
    M-->>G: mensaje
    G->>G: guardar en historial y registrar auditoría
    G-->>S: mensaje
    S->>N: enviar(mensaje a QA)
    N->>N: EmailDecorador / SMSDecorador → NotificadorInApp
    S-->>UI: mensaje
    UI-->>U: Tarea movida
```

## 4. Secuencia 2 — Aprobación de un hito

```mermaid
sequenceDiagram
    participant S as ServicioProyectos
    participant L as LiderTecnicoAprobador
    participant G as GerenteAprobador
    participant C as ClienteAprobador
    S->>L: manejar(solicitud)
    alt Líder rechaza (tareas sin terminar)
        L-->>S: False (hito RECHAZADO)
    else Líder aprueba
        L->>G: manejar(solicitud)
        alt Gerente rechaza (presupuesto o retraso)
            G-->>L: False
            L-->>S: False (hito RECHAZADO)
        else Gerente aprueba
            G->>C: manejar(solicitud)
            alt Cliente rechaza (sin conformidad)
                C-->>S: False (hito RECHAZADO)
            else Cliente aprueba
                C-->>S: True (hito APROBADO)
            end
        end
    end
```

## 5. Estados de una tarea

```mermaid
stateDiagram-v2
    [*] --> PorHacer
    PorHacer --> EnProgreso
    EnProgreso --> EnRevision
    EnRevision --> Terminada
    EnRevision --> EnProgreso : QA devuelve la tarea
    PorHacer --> [*] : eliminar
    EnProgreso --> [*] : eliminar
    EnRevision --> [*] : eliminar
    Terminada --> [*] : eliminar
    note right of EnProgreso
        Cada movimiento y cada eliminación
        se puede deshacer y rehacer (Command)
    end note
```

## 6. Estados de un hito

```mermaid
stateDiagram-v2
    [*] --> Pendiente
    Pendiente --> EnAprobacion : solicitar aprobación
    EnAprobacion --> Aprobado : líder, gerente y cliente aprueban
    EnAprobacion --> Rechazado : algún eslabón rechaza
    Rechazado --> EnAprobacion : nueva solicitud
    Aprobado --> [*]
```

## 7. Actividad — Crear proyecto

```mermaid
flowchart TD
    A([Inicio]) --> B{Elegir plantilla}
    B -->|Scrum| C[Director configura el Builder]
    B -->|MVP| C
    B -->|Personalizado| C
    C --> D["Builder: agregar hitos, tareas y presupuesto"]
    D --> E["build()"]
    E --> F{¿Datos válidos?}
    F -->|No| G[Mostrar error de validación]
    G --> B
    F -->|Sí| H[Registrar proyecto]
    H --> I[Notificar al equipo]
    I --> J([Fin])
```
