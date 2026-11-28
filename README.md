# DevTrack – Sistema de Gestión de Proyectos de Desarrollo de Software

Proyecto final del curso **Diseño de Patrones** (UTP).

DevTrack permite a los equipos de software gestionar proyectos, tareas y asignaciones,
controlar el avance de los hitos mediante un flujo de aprobación (líder → gerente → cliente)
y notificar las actualizaciones por in-app, email o SMS. Se puede usar con **interfaz
gráfica** o desde la **consola**.

## Patrones de diseño

| Tipo | Patrón | Uso en DevTrack |
|---|---|---|
| Creacional | Singleton | Configuración global del sistema |
| Creacional | Builder | Construcción paso a paso de un proyecto complejo |
| Estructural | Adapter | Vistas de datos para cada rol: desarrollador, QA y cliente |
| Estructural | Decorator | Notificaciones personalizables: in-app, email y SMS |
| Comportamiento | Command | Acciones sobre tareas (crear, mover, eliminar) con deshacer/rehacer |
| Comportamiento | Chain of Responsibility | Flujo de aprobación de hitos: líder → gerente → cliente |

## Tecnologías

- Python 3.10 o superior (clases abstractas con el módulo `abc`)
- `rich` para la interfaz de consola y `tkinter` para la interfaz gráfica
- `pytest` para las pruebas

## Instalación

```bash
git clone https://github.com/FabiCasC/devtrack-gestion-proyectos.git
cd devtrack-gestion-proyectos
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
```

## Ejecución

```bash
python main.py             # pregunta el modo: 1) interfaz gráfica  2) consola
python main.py --gui       # abre directamente la interfaz gráfica
python main.py --consola   # abre directamente la consola
```

El detalle de cada pantalla y el guion de la demostración están en
`docs/04_manual_usuario.md`.

Para ingresar se usa el correo y la contraseña de un usuario de demostración, por
ejemplo `ana@devtrack.pe` con `ana123` (líder técnico). La lista completa está en el manual.

## Pruebas

```bash
python -m pytest -v
```

## Estructura

```
devtrack/
├── dominio/          # Entidades: Proyecto, Tarea, Hito, Usuario
├── creacionales/     # Singleton y Builder
├── estructurales/    # Adapter y Decorator
├── comportamiento/   # Command y Chain of Responsibility
├── servicios/        # Capa de aplicación
└── presentacion/     # Interfaz gráfica y consola
tests/                # Pruebas unitarias y de integración
docs/                 # Requisitos, UML, justificación de patrones y manual
```

## Equipo

| Integrante | Usuario GitHub | Responsabilidad |
|---|---|---|
| Fabiana Castro | FabiCasC | Dominio, patrones creacionales (Singleton, Builder) e integración |
| | jgeorge-glitch | Patrones estructurales (Adapter, Decorator) y requisitos |
| | mkcamacho159-droid | Patrones de comportamiento (Command, Chain of Responsibility) y UML |
| Jonathan Gomez | mr-cigarette | Capa de servicio, interfaz gráfica, consola y manual de usuario |
