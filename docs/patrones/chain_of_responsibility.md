# Patrón Chain of Responsibility

> **Nota:** en el curso este patrón solo aparece en el mapa conceptual de la Sesión 12, sin desarrollo. Por eso se usó la definición clásica de **GoF** y sus nombres: Manejador, ManejadorConcreto y Cliente.

## 1. Intención
Evitar acoplar al emisor de una solicitud con su receptor, dando a varios objetos la oportunidad de manejarla: se encadenan y la solicitud pasa por ellos hasta que uno la rechaza o termina la cadena.

## 2. Problema en DevTrack
Un hito solo se cierra si lo aprueban, **en orden**, el líder técnico (calidad técnica), el gerente (plazo y presupuesto) y el cliente (conformidad). Si cualquiera rechaza, el proceso se corta. Un solo bloque de `if` anidados sería rígido y difícil de extender.

## 3. Participantes

| Rol del patrón | Clase real |
|---|---|
| Manejador | `ManejadorAprobacion` (`devtrack/comportamiento/aprobacion.py`) |
| ManejadorConcreto | `LiderTecnicoAprobador`, `GerenteAprobador`, `ClienteAprobador` |
| Cliente | Capa de servicio, mediante `crear_cadena_aprobacion()` y `solicitar_aprobacion()` |

## 4. Fragmento de código real

```python
def manejar(self, solicitud: SolicitudAprobacion) -> bool:
    aprobado, motivo = self.evaluar(solicitud)
    hito = solicitud.hito
    if aprobado:
        hito.historial_aprobacion.append(f"{self.rol} APROBÓ: {motivo}")
    else:
        hito.historial_aprobacion.append(f"{self.rol} RECHAZÓ: {motivo}")
        hito.estado = EstadoHito.RECHAZADO
        return False
    if self._siguiente is not None:
        return self._siguiente.manejar(solicitud)
    hito.estado = EstadoHito.APROBADO
    return True
```

Es un método plantilla en la clase base: cada subclase solo implementa `evaluar()` con su criterio. Si un eslabón rechaza, devuelve `False` sin llamar al siguiente (se corta la cadena); si aprueba, delega. Solo el último eslabón aprobado marca el hito como `APROBADO`.

## 5. ¿Por qué este patrón y no otro?
**Chain vs State:** State modela cómo cambia *un* objeto según su estado; aquí son *varios* responsables independientes en secuencia que pueden cortar el flujo.

## 6. Cuándo NO usarlo
No se justifica si siempre hay un único aprobador o si el orden de aprobación no importa.

## 7. Ventajas y desventajas
**Ventajas:** bajo acoplamiento; se puede agregar o reordenar aprobadores (p. ej. QA o Seguridad) sin tocar los existentes; el historial de cada decisión queda registrado.
**Desventajas:** la solicitud puede no ser manejada si la cadena está mal armada y depurar el recorrido es menos directo que un flujo lineal.

## 8. Principio SOLID relacionado
**Abierto/Cerrado** (nuevos aprobadores sin modificar los demás) y **Responsabilidad Única** (cada eslabón valida un solo criterio).