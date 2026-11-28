"""Patrón ADAPTER — vistas del proyecto según el rol del usuario.

Problema que resuelve en DevTrack
---------------------------------
La interfaz (gráfica o consola) solo sabe mostrar un objeto que tenga ``titulo()``,
``columnas()`` y ``filas()``. El ``Proyecto`` del dominio tiene una interfaz distinta
y, además, cada rol necesita ver los datos de forma diferente:

* Desarrollador: sus tareas (o las que no tienen responsable), de mayor a menor prioridad.
* QA: solo las tareas en revisión o terminadas.
* Cliente: el avance por hito, sin datos internos (sin horas ni responsables).

Participantes (Sesión 08)
-------------------------
* Target  -> ``VistaProyecto`` (el contrato que espera la interfaz).
* Adaptee -> ``Proyecto`` (clase del dominio, no se modifica).
* Adapter -> ``VistaDesarrolladorAdapter``, ``VistaQAAdapter`` y ``VistaClienteAdapter``
  (adaptadores de objeto: guardan el ``Proyecto`` por composición).
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from devtrack.dominio.modelos import EstadoTarea, Proyecto, Rol, Tarea, Usuario


class VistaProyecto(ABC):
    """Target: interfaz que usa la capa de presentación para mostrar un proyecto."""

    @abstractmethod
    def titulo(self) -> str:
        """Título que se muestra encima de la tabla."""

    @abstractmethod
    def columnas(self) -> list[str]:
        """Nombres de las columnas de la tabla."""

    @abstractmethod
    def filas(self) -> list[list[str]]:
        """Filas de la tabla; cada celda ya es texto."""


class VistaDesarrolladorAdapter(VistaProyecto):
    """Adapter: tareas del desarrollador (o sin responsable), por prioridad descendente."""

    def __init__(self, proyecto: Proyecto, usuario: Usuario) -> None:
        self._proyecto = proyecto
        self._usuario = usuario

    def titulo(self) -> str:
        return f"Mis tareas en {self._proyecto.nombre} ({self._usuario.nombre})"

    def columnas(self) -> list[str]:
        return ["#", "Tarea", "Estado", "Prioridad", "Horas"]

    def _tareas_visibles(self) -> list[Tarea]:
        propias = [
            t for t in self._proyecto.tareas
            if t.responsable is None or t.responsable.email == self._usuario.email
        ]
        # sorted es estable: a igual prioridad se conserva el orden original.
        return sorted(propias, key=lambda t: t.prioridad.value, reverse=True)

    def filas(self) -> list[list[str]]:
        return [
            [str(t.id), t.titulo, t.estado.value, t.prioridad.name.title(),
             f"{t.horas_estimadas:g}"]
            for t in self._tareas_visibles()
        ]


class VistaQAAdapter(VistaProyecto):
    """Adapter: cola de QA (tareas en revisión o terminadas)."""

    _ESTADOS_QA = (EstadoTarea.EN_REVISION, EstadoTarea.TERMINADA)

    def __init__(self, proyecto: Proyecto) -> None:
        self._proyecto = proyecto

    def titulo(self) -> str:
        return f"Cola de QA — {self._proyecto.nombre}"

    def columnas(self) -> list[str]:
        return ["#", "Tarea", "Estado", "Responsable"]

    def filas(self) -> list[list[str]]:
        return [
            [str(t.id), t.titulo, t.estado.value,
             t.responsable.nombre if t.responsable else "Sin asignar"]
            for t in self._proyecto.tareas
            if t.estado in self._ESTADOS_QA
        ]


class VistaClienteAdapter(VistaProyecto):
    """Adapter: avance por hito, sin horas ni responsables (datos internos)."""

    def __init__(self, proyecto: Proyecto) -> None:
        self._proyecto = proyecto

    def titulo(self) -> str:
        return f"Avance de {self._proyecto.nombre}: {self._proyecto.avance()}%"

    def columnas(self) -> list[str]:
        return ["Hito", "Fecha límite", "Estado", "Avance"]

    def _avance_hito(self, hito) -> str:
        tareas = self._proyecto.tareas_de_hito(hito)
        if not tareas:
            return "—"
        terminadas = sum(1 for t in tareas if t.estado == EstadoTarea.TERMINADA)
        return f"{round(terminadas * 100 / len(tareas))}%"

    def filas(self) -> list[list[str]]:
        return [
            [h.nombre, h.fecha_limite.isoformat(), h.estado.value, self._avance_hito(h)]
            for h in self._proyecto.hitos
        ]


def crear_vista(proyecto: Proyecto, usuario: Usuario) -> VistaProyecto:
    """Factory simple: elige el adaptador según el rol del usuario."""
    if usuario.rol == Rol.QA:
        return VistaQAAdapter(proyecto)
    if usuario.rol == Rol.CLIENTE:
        return VistaClienteAdapter(proyecto)
    return VistaDesarrolladorAdapter(proyecto, usuario)
