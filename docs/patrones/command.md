# Patrón Command

## 1. Intención
Encapsular una petición como un objeto, de modo que se pueda parametrizar, guardar en un historial, deshacer/rehacer y auditar, sin que quien la pide conozca cómo se ejecuta.

## 2. Problema en DevTrack
Crear, mover y eliminar tareas son acciones que el usuario quiere poder **deshacer y rehacer**, y que el equipo necesita **auditar** (quién hizo qué y cuándo). Si la interfaz llamara directamente a `Proyecto`, no habría historial ni registro.

## 3. Participantes

| Rol del patrón | Clase real |
|---|---|
| Comando | `Comando` (`devtrack/comportamiento/comandos.py`) |
| ComandoConcreto | `CrearTareaComando`, `MoverTareaComando`, `EliminarTareaComando` |
| Receptor | `Proyecto` |
| Invocador | `GestorComandos` |
| Cliente | Capa de servicio (`ServicioProyectos`) |

## 4. Fragmento de código real

```python
def ejecutar(self, comando: Comando) -> str:
    """Ejecuta el comando; si falla, no entra al historial ni a la auditoría."""
    mensaje = comando.ejecutar()
    self._hechos.append(comando)
    self._deshechos.clear()
    self._registrar(mensaje)
    return mensaje
```

`comando.ejecutar()` va primero: si lanza una excepción, las líneas siguientes nunca se ejecutan y el comando fallido no queda en el historial. Al ejecutar una acción nueva se vacía `_deshechos`, porque ya no tiene sentido rehacer lo anterior. `deshacer()` saca de `_hechos` y pasa a `_deshechos`; `rehacer()` hace el camino inverso. Cada comando guarda lo mínimo para revertirse: `MoverTareaComando` el estado anterior; `EliminarTareaComando` la tarea, su posición y los hitos que la contenían.

## 5. ¿Por qué este patrón y no otro?
**Command vs Memento:** Memento copiaría todo el proyecto en cada cambio; Command guarda solo lo necesario para revertir y además permite auditar cada operación.

## 6. Cuándo NO usarlo
No se usa para operaciones de solo lectura (consultar o listar tareas): no hay nada que deshacer ni auditar.

## 7. Ventajas y desventajas
**Ventajas:** desacopla a quien pide la acción de quien la ejecuta; permite deshacer/rehacer, auditoría y agregar comandos nuevos sin modificar el invocador.
**Desventajas:** aumenta el número de clases (una por acción) y cada comando debe saber cómo revertirse correctamente.

## 8. Principio SOLID relacionado
Desacoplamiento entre quien pide y quien ejecuta: **Responsabilidad Única** (cada comando hace una cosa; el gestor solo administra historial y auditoría) e **Inversión de Dependencias** (el gestor depende de la abstracción `Comando`, no de comandos concretos).