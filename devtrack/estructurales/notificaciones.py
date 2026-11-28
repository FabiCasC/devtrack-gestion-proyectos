"""Patrón DECORATOR — notificaciones por in-app, email y SMS.

Problema que resuelve en DevTrack
---------------------------------
Cada usuario elige sus canales: in-app siempre, y email y/o SMS de forma opcional.
Con herencia habría una clase por combinación (EmailSms, EmailInApp...). Con Decorator
se envuelve el notificador base con los canales elegidos, en tiempo de ejecución y sin
modificar código existente (Principio Abierto/Cerrado). El envío es SIMULADO.

Participantes (Sesión 09)
-------------------------
* Componente         -> ``Notificador``
* ComponenteConcreto -> ``NotificadorInApp``
* Decorador          -> ``NotificadorDecorador``
* DecoradorConcreto  -> ``EmailDecorador`` y ``SMSDecorador``
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from devtrack.dominio.modelos import Usuario


class Notificador(ABC):
    """Componente: contrato común de todos los notificadores."""

    @abstractmethod
    def enviar(self, destinatario: Usuario, mensaje: str) -> list[str]:
        """Envía el mensaje y devuelve la lista de entregas realizadas."""


class NotificadorInApp(Notificador):
    """ComponenteConcreto: notificación dentro de la aplicación (siempre activa)."""

    def __init__(self) -> None:
        self.bandeja: list[tuple[str, str]] = []

    def enviar(self, destinatario: Usuario, mensaje: str) -> list[str]:
        self.bandeja.append((destinatario.email, mensaje))
        return [f"[IN-APP] {destinatario.nombre}: {mensaje}"]


class NotificadorDecorador(Notificador):
    """Decorador: envuelve a otro Notificador y delega en él."""

    def __init__(self, envuelto: Notificador) -> None:
        self._envuelto = envuelto

    def enviar(self, destinatario: Usuario, mensaje: str) -> list[str]:
        return self._envuelto.enviar(destinatario, mensaje)


class EmailDecorador(NotificadorDecorador):
    """DecoradorConcreto: agrega el canal de email (simulado)."""

    def enviar(self, destinatario: Usuario, mensaje: str) -> list[str]:
        entregas = super().enviar(destinatario, mensaje)
        return entregas + [f"[EMAIL → {destinatario.email}] {mensaje}"]


class SMSDecorador(NotificadorDecorador):
    """DecoradorConcreto: agrega el canal SMS (simulado, máximo 160 caracteres)."""

    def enviar(self, destinatario: Usuario, mensaje: str) -> list[str]:
        entregas = super().enviar(destinatario, mensaje)
        if not destinatario.telefono:
            return entregas + [f"[SMS omitido: {destinatario.nombre} no tiene teléfono]"]
        return entregas + [f"[SMS → {destinatario.telefono}] {mensaje[:160]}"]


_DECORADORES: dict[str, type[NotificadorDecorador]] = {
    "email": EmailDecorador,
    "sms": SMSDecorador,
}


def registrar_canal(nombre: str, decorador: type[NotificadorDecorador]) -> None:
    """Punto de extensión: agrega un canal nuevo (ej. Slack) sin modificar este módulo."""
    _DECORADORES[nombre.lower()] = decorador


def canales_disponibles() -> list[str]:
    """Devuelve ["in-app", *claves de _DECORADORES]."""
    return ["in-app", *_DECORADORES.keys()]


def construir_notificador(canales: list[str], base: Notificador | None = None) -> Notificador:
    """Parte de ``base`` (o NotificadorInApp()) y lo envuelve, en orden, con el decorador
    de cada canal de la lista (ignora mayúsculas y canales desconocidos como "in-app")."""
    notificador: Notificador = base if base is not None else NotificadorInApp()
    for canal in canales:
        decorador = _DECORADORES.get(canal.lower())
        if decorador is not None:
            notificador = decorador(notificador)
    return notificador
