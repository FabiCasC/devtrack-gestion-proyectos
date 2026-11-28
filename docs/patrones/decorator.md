# Patrón Decorator — Notificaciones por in-app, email y SMS

## 1. Intención
Agregar responsabilidades a un objeto de forma dinámica, ofreciendo una alternativa flexible
a la herencia para extender funcionalidad.

## 2. Problema en DevTrack
Cada usuario elige sus canales de notificación: in-app siempre, y email y/o SMS opcionales.
Con herencia habría una clase por cada combinación (EmailSms, EmailInApp...) y crecería sin
control al agregar canales. El envío es simulado.

## 3. Participantes

| Rol del patrón | Clase real |
|---|---|
| Componente | `Notificador` (clase abstracta) |
| ComponenteConcreto | `NotificadorInApp` |
| Decorador | `NotificadorDecorador` |
| DecoradorConcreto | `EmailDecorador`, `SMSDecorador` |

## 4. Código real (`devtrack/estructurales/notificaciones.py`)

```python
class EmailDecorador(NotificadorDecorador):
    def enviar(self, destinatario: Usuario, mensaje: str) -> list[str]:
        entregas = super().enviar(destinatario, mensaje)
        return entregas + [f"[EMAIL → {destinatario.email}] {mensaje}"]
```

Primero se ejecuta el notificador envuelto (`super().enviar`) y luego se agrega el canal
propio. Así `SMSDecorador(EmailDecorador(NotificadorInApp()))` entrega IN-APP, EMAIL y SMS en
ese orden. `registrar_canal("slack", SlackDecorador)` permite añadir un canal nuevo sin tocar
el módulo.

## 5. ¿Por qué este patrón y no otro?
- **Decorator vs herencia:** la herencia obliga a una clase por combinación y se decide en
  tiempo de compilación; Decorator combina canales en tiempo de ejecución.
- **Decorator vs Strategy:** Strategy elige *una* forma de enviar; aquí se *acumulan* varios
  canales sobre el mismo mensaje.

## 6. Cuándo NO usarlo
Cuando solo existe un canal fijo, cuando el orden de los envoltorios importa de forma crítica
y es difícil de controlar, o cuando hay tantas capas que depurar se vuelve complicado.

## 7. Ventajas y desventajas
**Ventajas:** más flexible que la herencia; combina comportamientos en ejecución; respeta
Abierto/Cerrado; evita clases por cada combinación.
**Desventajas:** muchos objetos pequeños; el orden de los decoradores afecta el resultado;
es más difícil de depurar que una clase única.

## 8. Principio SOLID relacionado
- **Abierto/Cerrado:** se agregan canales nuevos (Slack, WhatsApp) creando un decorador y
  registrándolo, sin modificar el código existente.
