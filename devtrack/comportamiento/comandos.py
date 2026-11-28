"""Patrón COMMAND — acciones sobre tareas con deshacer, rehacer y auditoría.

Problema que resuelve en DevTrack
---------------------------------
Crear, mover y eliminar tareas son acciones que el usuario quiere poder
**deshacer/rehacer** y que el equipo necesita **auditar**. Al encapsular cada
acción en un objeto se puede guardar un historial y registrar cada operación sin
que la interfaz conozca cómo se ejecuta.

Participantes (nombres del curso, Sesión 13)
--------------------------------------------
- **Comando**           -> ``Comando`` (interfaz con ``ejecutar()`` y ``deshacer()``).
- **ComandoConcreto**   -> ``CrearTareaComando``, ``MoverTareaComando`` y
  ``EliminarTareaComando``.
- **Receptor**          -> ``Proyecto`` (contiene la lógica real sobre sus tareas).
- **Invocador**         -> ``GestorComandos`` (ejecuta, guarda el historial y audita).
- **Cliente**           -> la capa de servicio, que crea los comandos y se los
  entrega al invocador.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime

from devtrack.dominio.modelos import EstadoTarea, Hito, Proyecto, Tarea
from devtrack.excepciones import SinAccionesError, ValidacionError


class Comando(ABC):
    """Interfaz común de todas las acciones reversibles (rol: Comando)."""

    @abstractmethod
    def ejecutar(self) -> str:
        """Realiza la acción y devuelve un mensaje descriptivo."""

    @abstractmethod
    def deshacer(self) -> str:
        """Revierte la acción y devuelve un mensaje descriptivo."""


class CrearTareaComando(Comando):
    """Agrega una tarea al proyecto y, opcionalmente, a un hito (ComandoConcreto)."""

    def __init__(self, proyecto: Proyecto, tarea: Tarea, hito: str | None = None) -> None:
        self._proyecto = proyecto
        self._tarea = tarea
        # Se busca aquí para que un hito inexistente falle antes de ejecutar.
        self._hito: Hito | None = proyecto.buscar_hito(hito) if hito is not None else None

    def ejecutar(self) -> str:
        self._proyecto.agregar_tarea(self._tarea)
        if self._hito is not None and self._tarea.id not in self._hito.tareas_ids:
            self._hito.tareas_ids.append(self._tarea.id)
        return f"Tarea #{self._tarea.id} '{self._tarea.titulo}' creada"

    def deshacer(self) -> str:
        self._proyecto.quitar_tarea(self._tarea.id)
        if self._hito is not None and self._tarea.id in self._hito.tareas_ids:
            self._hito.tareas_ids.remove(self._tarea.id)
        return f"Se deshizo la creación de la tarea #{self._tarea.id}"


class MoverTareaComando(Comando):
    """Cambia el estado de una tarea recordando el anterior (ComandoConcreto)."""

    def __init__(self, proyecto: Proyecto, tarea_id: int, nuevo_estado: EstadoTarea) -> None:
        self._proyecto = proyecto
        self._tarea_id = tarea_id
        self._nuevo_estado = nuevo_estado
        self._estado_anterior: EstadoTarea | None = None

    def ejecutar(self) -> str:
        tarea = self._proyecto.buscar_tarea(self._tarea_id)
        if tarea.estado is self._nuevo_estado:
            raise ValidacionError(
                f"La tarea #{self._tarea_id} ya está en '{self._nuevo_estado.value}'."
            )
        self._estado_anterior = tarea.estado
        tarea.estado = self._nuevo_estado
        return (
            f"Tarea #{self._tarea_id} movida: "
            f"{self._estado_anterior.value} → {self._nuevo_estado.value}"
        )

    def deshacer(self) -> str:
        tarea = self._proyecto.buscar_tarea(self._tarea_id)
        tarea.estado = self._estado_anterior
        return f"Tarea #{self._tarea_id} regresó a '{self._estado_anterior.value}'"


class EliminarTareaComando(Comando):
    """Quita una tarea guardando lo necesario para restaurarla igual (ComandoConcreto)."""

    def __init__(self, proyecto: Proyecto, tarea_id: int) -> None:
        self._proyecto = proyecto
        self._tarea_id = tarea_id
        self._tarea: Tarea | None = None
        self._posicion = 0
        # (hito, posición del id dentro del hito) para restaurar en el mismo lugar.
        self._hitos: list[tuple[Hito, int]] = []

    def ejecutar(self) -> str:
        tarea = self._proyecto.buscar_tarea(self._tarea_id)  # lanza TareaNoEncontradaError
        self._tarea = tarea
        self._posicion = self._proyecto.tareas.index(tarea)
        self._hitos = [
            (hito, hito.tareas_ids.index(self._tarea_id))
            for hito in self._proyecto.hitos
            if self._tarea_id in hito.tareas_ids
        ]
        self._proyecto.quitar_tarea(self._tarea_id)
        for hito, _ in self._hitos:
            hito.tareas_ids.remove(self._tarea_id)
        return f"Tarea #{tarea.id} '{tarea.titulo}' eliminada"

    def deshacer(self) -> str:
        self._proyecto.tareas.insert(self._posicion, self._tarea)
        for hito, posicion in self._hitos:
            hito.tareas_ids.insert(posicion, self._tarea_id)
        return f"Tarea #{self._tarea_id} restaurada"


class GestorComandos:
    """Invocador: ejecuta comandos, guarda el historial y registra la auditoría."""

    def __init__(self, usuario: str = "sistema", auditoria: list[str] | None = None) -> None:
        self.usuario = usuario
        # Si se recibe una lista, se comparte: el servicio tiene un único registro.
        self.auditoria: list[str] = auditoria if auditoria is not None else []
        self._hechos: list[Comando] = []
        self._deshechos: list[Comando] = []

    def ejecutar(self, comando: Comando) -> str:
        """Ejecuta el comando; si falla, no entra al historial ni a la auditoría."""
        mensaje = comando.ejecutar()
        self._hechos.append(comando)
        self._deshechos.clear()
        self._registrar(mensaje)
        return mensaje

    def deshacer(self) -> str:
        """Revierte la última acción hecha."""
        if not self._hechos:
            raise SinAccionesError("No hay acciones para deshacer.")
        comando = self._hechos.pop()
        mensaje = comando.deshacer()
        self._deshechos.append(comando)
        self._registrar(mensaje)
        return mensaje

    def rehacer(self) -> str:
        """Vuelve a ejecutar la última acción deshecha."""
        if not self._deshechos:
            raise SinAccionesError("No hay acciones para rehacer.")
        comando = self._deshechos.pop()
        try:
            mensaje = comando.ejecutar()
        except Exception:
            self._deshechos.append(comando)  # no se pierde si no se pudo rehacer
            raise
        self._hechos.append(comando)
        mensaje = "Rehecho: " + mensaje
        self._registrar(mensaje)
        return mensaje

    def _registrar(self, mensaje: str) -> None:
        marca = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.auditoria.append(f"{marca} | {self.usuario} | {mensaje}")