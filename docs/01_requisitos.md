# Requisitos del sistema — DevTrack

## 1. Problema

Los equipos de desarrollo gestionan sus proyectos en hojas de cálculo y chats: no hay
trazabilidad de los cambios, los hitos se cierran sin una aprobación formal, cada rol recibe
información que no necesita y los avisos no llegan por el canal adecuado. DevTrack centraliza
proyectos, tareas, asignaciones e hitos, y notifica las actualizaciones.

## 2. Actores

| Actor | Qué hace |
|---|---|
| Desarrollador | Ve y trabaja sus tareas, cambia su estado y registra horas. |
| QA | Revisa las tareas en revisión o terminadas y valida la calidad. |
| Líder técnico | Organiza las tareas, asigna responsables y es el primer aprobador de hitos. |
| Gerente de proyecto | Controla presupuesto y plazos; aprueba hitos en segunda instancia. |
| Cliente | Consulta el avance por hito (sin datos internos) y da la aprobación final. |
| Sistema de notificaciones | Envía avisos por in-app, email y/o SMS según el canal elegido por cada usuario. |

## 3. Requisitos funcionales

| ID | Descripción | Patrón relacionado |
|---|---|---|
| RF-01 | Crear un proyecto con todos sus datos validados | Builder |
| RF-02 | Plantillas predefinidas Scrum y MVP | Builder (Director) |
| RF-03 | Crear tareas | Command |
| RF-04 | Mover tareas entre estados | Command |
| RF-05 | Eliminar tareas | Command |
| RF-06 | Deshacer y rehacer acciones | Command |
| RF-07 | Auditoría de acciones | Command |
| RF-08 | Mostrar la vista del proyecto según el rol | Adapter |
| RF-09 | Aprobación de hitos: líder → gerente → cliente | Chain of Responsibility |
| RF-10 | Notificaciones por in-app, email y SMS | Decorator |
| RF-11 | Configuración global única | Singleton |
| RF-12 | Permisos por rol | — |
| RF-13 | Porcentaje de avance del proyecto | — |
| RF-14 | Uso con interfaz gráfica o por consola | — |

## 4. Requisitos no funcionales

| Categoría | Requisito |
|---|---|
| Mantenibilidad | Código organizado en capas y siguiendo los principios SOLID. |
| Extensibilidad | Agregar canales o vistas sin modificar código existente (Abierto/Cerrado). |
| Confiabilidad | Errores controlados mediante excepciones propias (`DevTrackError` y derivadas). |
| Usabilidad | Interfaz gráfica y consola, ambas en español. |
| Seguridad | Permisos por rol; el cliente no ve datos internos (horas, responsables). |
| Calidad | Pruebas automáticas con pytest. |
| Portabilidad | Funciona en Windows, macOS y Linux con Python 3.10 o superior. |
| Rendimiento | Tiempo de respuesta menor a 1 segundo. |
