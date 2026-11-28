# Patrón Adapter — Vistas del proyecto por rol

## 1. Intención
Convertir la interfaz de una clase en otra interfaz que el cliente espera, de modo que clases
con interfaces incompatibles puedan trabajar juntas.

## 2. Problema en DevTrack
La interfaz (gráfica o consola) solo sabe mostrar un objeto con `titulo()`, `columnas()` y
`filas()`. El `Proyecto` del dominio no ofrece esos métodos. Además, cada rol debe ver datos
distintos: el desarrollador sus tareas, QA su cola de revisión y el cliente solo el avance por
hito, sin horas ni responsables.

## 3. Participantes

| Rol del patrón | Clase real |
|---|---|
| Target | `VistaProyecto` (clase abstracta) |
| Adaptee | `Proyecto` (`devtrack/dominio/modelos.py`, no se modifica) |
| Adapter | `VistaDesarrolladorAdapter`, `VistaQAAdapter`, `VistaClienteAdapter` |
| Cliente | Interfaz gráfica y consola, que solo conocen `VistaProyecto` |

## 4. Código real (`devtrack/estructurales/vistas.py`)

```python
class VistaQAAdapter(VistaProyecto):
    _ESTADOS_QA = (EstadoTarea.EN_REVISION, EstadoTarea.TERMINADA)

    def __init__(self, proyecto: Proyecto) -> None:
        self._proyecto = proyecto

    def filas(self) -> list[list[str]]:
        return [
            [str(t.id), t.titulo, t.estado.value,
             t.responsable.nombre if t.responsable else "Sin asignar"]
            for t in self._proyecto.tareas
            if t.estado in self._ESTADOS_QA
        ]
```

El adaptador guarda el `Proyecto` por composición y traduce sus datos al formato de tabla
que exige `VistaProyecto`. La función `crear_vista(proyecto, usuario)` elige el adaptador
según el rol.

## 5. ¿Por qué este patrón y no otro?
- **Adapter vs Facade:** Facade simplifica *muchas* llamadas a un subsistema; aquí una sola
  clase (`Proyecto`) no encaja con el contrato que espera la interfaz.
- **Adapter vs modificar `Proyecto`:** meter `titulo()/columnas()/filas()` en el dominio lo
  mezclaría con la presentación y habría que reabrir una clase ya probada.

## 6. Cuándo NO usarlo
Cuando puedes cambiar la clase original sin problema, o cuando la diferencia entre interfaces
es mínima. También si solo hay un cliente y una vista: un adaptador sería complejidad extra.

## 7. Ventajas y desventajas
**Ventajas:** reutiliza código existente sin modificarlo; separa la conversión de interfaz de la
lógica de negocio; agregar una vista nueva es crear una clase nueva.
**Desventajas:** agrega clases y un nivel de indirección; si hay muchos adaptadores, la
estructura se vuelve más grande.

## 8. Principio SOLID relacionado
- **Responsabilidad Única:** cada adaptador se encarga de una sola vista.
- **Inversión de dependencias:** la interfaz depende de la abstracción `VistaProyecto`, no
  de `Proyecto` ni de los adaptadores concretos.
