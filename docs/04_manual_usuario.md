# 4. Manual de usuario

DevTrack puede usarse de dos formas: con **interfaz gráfica** (ventanas) o desde la
**consola**. Ambas ofrecen las mismas funciones porque usan la misma capa de servicio.

## 4.1 Cómo ejecutar el sistema

Requisitos: Python 3.10 o superior.

```bash
pip install -r requirements.txt
python main.py             # pregunta el modo: 1) interfaz gráfica  2) consola
python main.py --gui       # abre directamente la interfaz gráfica
python main.py --consola   # abre directamente la consola
```

Si el equipo no tiene Tkinter instalado, el sistema abre la consola de forma automática.

## 4.2 Usuarios de demostración

Al iniciar se carga el proyecto **App Cafetería** (cliente Café Andino S.A.C.), con
3 sprints y 5 tareas. Se ingresa con el correo y la contraseña de uno de estos usuarios.
Las contraseñas no se guardan en texto plano: el sistema almacena solo su hash.

| Usuario | Correo | Contraseña | Rol | Canales de aviso | Qué puede hacer |
|---|---|---|---|---|---|
| Ana Torres | ana@devtrack.pe | ana123 | Líder técnico | app y correo | Crear proyectos y tareas, mover y eliminar tareas, solicitar aprobaciones |
| Bruno Díaz | bruno@devtrack.pe | bruno123 | Desarrollador | app, correo y SMS | Crear, mover y eliminar tareas |
| Carla Ruiz | carla@devtrack.pe | carla123 | Desarrollador | app | Crear, mover y eliminar tareas |
| Diego Paz | diego@devtrack.pe | diego123 | QA | app y SMS | Mover tareas (por ejemplo, marcarlas como terminadas) |
| Elena Vega | elena@devtrack.pe | elena123 | Gerente de proyecto | app y correo | Las mismas acciones que el líder técnico |
| Felipe Ríos | felipe@cliente.com | felipe123 | Cliente | app y correo | Consultar el avance por hito |

## 4.3 Interfaz gráfica

La pantalla de inicio pide el correo y la contraseña. Si los datos no coinciden, se muestra
el mensaje "Usuario o contraseña incorrectos." y se puede intentar de nuevo. La pantalla principal tiene una barra lateral con el usuario, el proyecto actual
y las secciones. En la parte superior se ven el nombre del proyecto, el cliente y una
barra con el porcentaje de avance.

| Sección | Para qué sirve |
|---|---|
| Tablero | Muestra el proyecto según el rol: el desarrollador ve sus tareas, QA ve las tareas en revisión o terminadas y el cliente ve el avance por hito. |
| Tareas | Crear una tarea, moverla de estado, eliminarla, y deshacer o rehacer la última acción. |
| Hitos y aprobación | Ver los hitos y solicitar su aprobación. El resultado muestra la decisión del líder técnico, del gerente y del cliente. |
| Nuevo proyecto | Crear un proyecto con la plantilla Scrum, MVP o Personalizado, y elegir el equipo. |
| Notificaciones | Avisos enviados por la aplicación, por correo y por SMS. |
| Auditoría | Registro de cada acción con fecha y usuario. |
| Configuración | Parámetros globales del sistema y canales de aviso para todos los usuarios. |

Los botones que el rol no puede usar aparecen desactivados. Si una operación no es válida,
el sistema muestra un mensaje con el motivo y la aplicación sigue funcionando.

## 4.4 Consola

Al iniciar se ingresan el correo y la contraseña (la contraseña no se muestra al escribirla). Luego aparece este menú:

| Opción | Qué hace | Roles |
|---|---|---|
| 1 | Ver el tablero del proyecto según el rol | Todos |
| 2 | Seleccionar otro proyecto | Todos |
| 3 | Crear un proyecto (Scrum, MVP o personalizado) | Líder, gerente |
| 4 | Crear una tarea | Desarrollador, líder, gerente |
| 5 | Mover una tarea de estado | Desarrollador, QA, líder, gerente |
| 6 | Eliminar una tarea | Desarrollador, líder, gerente |
| 7 | Deshacer la última acción | Todos (solo sus acciones) |
| 8 | Rehacer una acción | Todos (solo sus acciones) |
| 9 | Solicitar la aprobación de un hito | Líder, gerente |
| 10 | Ver las notificaciones enviadas | Todos |
| 11 | Ver la auditoría de acciones | Todos |
| 12 | Ver y cambiar la configuración del sistema | Todos |
| 13 | Cambiar de usuario | Todos |
| 0 | Salir | Todos |

Los errores se muestran en rojo con el motivo y el programa vuelve al menú.

## 4.5 Guion de la demostración en vivo

**Flujo principal**

1. Bruno ingresa y ve sus tareas en el Tablero.
2. Bruno mueve la tarea 4 (Carrito de compras) a "En revisión"; Diego recibe el aviso por la aplicación y por SMS.
3. Bruno deshace y rehace la acción, y se revisa la Auditoría.
4. Diego (QA) marca la tarea 4 como terminada.
5. Ana solicita la aprobación del Sprint 1: el líder técnico, el gerente y el cliente aprueban.
6. Felipe (cliente) ve el avance por hito.

**Errores y extensión**

1. Ana solicita la aprobación del Sprint 2: el líder técnico la rechaza porque hay tareas pendientes.
2. Felipe intenta crear una tarea: el botón está desactivado y el servicio niega el acceso.
3. En Configuración se activa el correo para todos; desde ese momento todos reciben avisos por correo.
4. Se crea un proyecto personalizado con un hito que vence después del fin: el sistema muestra el error.
5. Se ejecuta `pytest -k nuevo_canal` para mostrar que se agrega un canal (Slack) sin modificar el código existente.
