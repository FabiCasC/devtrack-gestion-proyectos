"""Patrón CHAIN OF RESPONSIBILITY — aprobación de hitos.

Problema que resuelve en DevTrack
---------------------------------
Un hito solo se cierra si lo aprueban, **en orden**, el líder técnico (calidad
técnica), el gerente (plazo y presupuesto) y el cliente (conformidad). Cada
aprobador es una clase independiente que aprueba y pasa la solicitud al
siguiente, o rechaza y **corta la cadena**. Agregar un aprobador nuevo no obliga
a modificar los demás (Abierto/Cerrado).

Nota sobre los nombres
----------------------
En el curso, Chain of Responsibility solo aparece en el mapa conceptual de la
Sesión 12, sin desarrollo. Por eso se usan los nombres clásicos de GoF:

- **Manejador**         -> ``ManejadorAprobacion`` (interfaz + método plantilla).
- **ManejadorConcreto** -> ``LiderTecnicoAprobador``, ``GerenteAprobador`` y
  ``ClienteAprobador``.
- **Cliente**           -> la capa de servicio, que arma la cadena con
  ``crear_cadena_aprobacion()`` y lanza ``solicitar_aprobacion()``.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date

from devtrack.creacionales.configuracion import ConfiguracionSistema
from devtrack.dominio.modelos import EstadoHito, EstadoTarea, Hito, Proyecto
from devtrack.excepciones import AprobacionError


@dataclass
class SolicitudAprobacion:
    """Datos que viajan por la cadena."""

    proyecto: Proyecto
    hito: Hito
    costo_ejecutado: float = 0.0
    conformidad_cliente: bool = False
    fecha: date = field(default_factory=date.today)


class ManejadorAprobacion(ABC):
    """Eslabón de la cadena (rol: Manejador)."""

    rol: str = ""

    def __init__(self) -> None:
        self._siguiente: ManejadorAprobacion | None = None

    def establecer_siguiente(self, manejador: ManejadorAprobacion) -> ManejadorAprobacion:
        """Enlaza el siguiente eslabón y lo devuelve para poder encadenar."""
        self._siguiente = manejador
        return manejador

    def manejar(self, solicitud: SolicitudAprobacion) -> bool:
        """Método plantilla: evalúa, registra y decide si continúa o corta."""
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

    @abstractmethod
    def evaluar(self, solicitud: SolicitudAprobacion) -> tuple[bool, str]:
        """Aplica el criterio propio del aprobador: (aprobado, motivo)."""


class LiderTecnicoAprobador(ManejadorAprobacion):
    """Verifica que todas las tareas del hito estén terminadas."""

    rol = "Líder técnico"

    def evaluar(self, solicitud: SolicitudAprobacion) -> tuple[bool, str]:
        tareas = solicitud.proyecto.tareas_de_hito(solicitud.hito)
        if not tareas:
            return False, "el hito no tiene tareas asociadas"
        pendientes = [t for t in tareas if t.estado is not EstadoTarea.TERMINADA]
        if pendientes:
            ids = ", ".join(f"#{t.id}" for t in pendientes)
            return False, f"hay tareas sin terminar ({ids})"
        return True, f"{len(tareas)} tareas terminadas"


class GerenteAprobador(ManejadorAprobacion):
    """Verifica presupuesto y plazo (con la tolerancia de la configuración)."""

    rol = "Gerente"

    def evaluar(self, solicitud: SolicitudAprobacion) -> tuple[bool, str]:
        if solicitud.costo_ejecutado > solicitud.proyecto.presupuesto:
            return False, "el costo supera el presupuesto del proyecto"
        if solicitud.fecha > solicitud.hito.fecha_limite:
            dias = (solicitud.fecha - solicitud.hito.fecha_limite).days
            tolerancia = ConfiguracionSistema().obtener("dias_tolerancia_retraso", 0)
            if dias > tolerancia:
                return False, f"el hito está retrasado {dias} día(s)"
        return True, "dentro de plazo y presupuesto"


class ClienteAprobador(ManejadorAprobacion):
    """Verifica la conformidad del cliente."""

    rol = "Cliente"

    def evaluar(self, solicitud: SolicitudAprobacion) -> tuple[bool, str]:
        if not solicitud.conformidad_cliente:
            return False, "el cliente no dio su conformidad"
        return True, "conformidad otorgada"


def crear_cadena_aprobacion() -> ManejadorAprobacion:
    """Arma líder → gerente → cliente y devuelve el primer eslabón."""
    lider = LiderTecnicoAprobador()
    lider.establecer_siguiente(GerenteAprobador()).establecer_siguiente(ClienteAprobador())
    return lider


def solicitar_aprobacion(
    solicitud: SolicitudAprobacion, cadena: ManejadorAprobacion | None = None
) -> bool:
    """Lanza la aprobación del hito; un hito ya aprobado no se vuelve a aprobar."""
    hito = solicitud.hito
    if hito.estado is EstadoHito.APROBADO:
        raise AprobacionError(f"El hito '{hito.nombre}' ya fue aprobado.")
    hito.estado = EstadoHito.EN_APROBACION
    return (cadena or crear_cadena_aprobacion()).manejar(solicitud)
