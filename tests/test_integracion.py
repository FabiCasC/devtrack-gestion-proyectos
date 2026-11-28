"""Pruebas de integración: el servicio combina todos los patrones."""
from datetime import date, timedelta

import pytest

from devtrack.datos_demo import cargar_demo
from devtrack.dominio.modelos import EstadoTarea, Prioridad
from devtrack.excepciones import AccesoDenegadoError, ValidacionError
from devtrack.servicios.servicio_proyectos import ServicioProyectos
from main import elegir_modo


def test_flujo_completo_crear_mover_notificar_y_aprobar(usuarios):
    servicio = ServicioProyectos()
    hoy = date.today()
    proyecto = servicio.crear_proyecto(usuarios["lider"], "Portal", "ACME", hoy,
                                       hoy + timedelta(weeks=4), 20_000,
                                       equipo=list(usuarios.values()),
                                       hitos=[("Beta", hoy + timedelta(weeks=2))])
    servicio.crear_tarea(usuarios["dev"], proyecto, "Home", Prioridad.ALTA, 6,
                         usuarios["dev"], "Beta")
    tarea_id = proyecto.tareas[0].id
    servicio.mover_tarea(usuarios["dev"], proyecto, tarea_id, EstadoTarea.EN_REVISION)
    servicio.mover_tarea(usuarios["qa"], proyecto, tarea_id, EstadoTarea.TERMINADA)

    assert servicio.aprobar_hito(usuarios["lider"], proyecto, "Beta", 5_000, True)
    canales = {n.split("]")[0] for n in servicio.registro_notificaciones}
    assert {"[IN-APP", "[EMAIL → bruno@x.pe", "[SMS → 999111222"} <= canales
    assert len(servicio.auditoria()) == 3


def test_permisos_por_rol(usuarios, proyecto):
    servicio = ServicioProyectos()
    with pytest.raises(AccesoDenegadoError):
        servicio.crear_tarea(usuarios["cliente"], proyecto, "Hackear")
    with pytest.raises(AccesoDenegadoError):
        servicio.aprobar_hito(usuarios["dev"], proyecto, "Sprint 1", 0, True)


def test_configuracion_global_limita_horas_de_tarea(usuarios, proyecto):
    servicio = ServicioProyectos()
    servicio.config.establecer("max_horas_por_tarea", 8)
    with pytest.raises(ValidacionError):
        servicio.crear_tarea(usuarios["dev"], proyecto, "Tarea enorme", horas=20)


def test_deshacer_es_independiente_por_usuario(usuarios, proyecto):
    servicio = ServicioProyectos()
    servicio.crear_tarea(usuarios["dev"], proyecto, "A")
    servicio.crear_tarea(usuarios["lider"], proyecto, "B")
    servicio.deshacer(usuarios["dev"])
    assert [t.titulo for t in proyecto.tareas] == ["B"]


def test_datos_demo_cargan_sin_errores():
    servicio, usuarios = cargar_demo()
    proyecto = next(iter(servicio.proyectos.values()))
    assert len(proyecto.tareas) == 5 and len(usuarios) == 6
    assert servicio.auditoria() == [] and servicio.registro_notificaciones == []


def test_aprobacion_sprint_1_de_la_demo():
    servicio, usuarios = cargar_demo()
    proyecto = servicio.obtener_proyecto("App Cafetería")
    assert servicio.aprobar_hito(usuarios[0], proyecto, "Sprint 1", 5_000, True)
    assert not servicio.aprobar_hito(usuarios[0], proyecto, "Sprint 2", 5_000, True)


def test_inicio_de_sesion_con_usuario_y_contrasena():
    servicio, usuarios = cargar_demo()
    assert servicio.iniciar_sesion("bruno@devtrack.pe", "bruno123") is usuarios[1]
    with pytest.raises(AccesoDenegadoError):
        servicio.iniciar_sesion("bruno@devtrack.pe", "incorrecta")
    with pytest.raises(AccesoDenegadoError):
        servicio.iniciar_sesion("nadie@devtrack.pe", "bruno123")


@pytest.mark.parametrize("args, esperado", [(["--gui"], "gui"), (["--consola"], "consola")])
def test_elegir_modo_por_argumento(args, esperado):
    assert elegir_modo(args) == esperado


def test_elegir_modo_preguntando():
    assert elegir_modo([], entrada=lambda _: "2") == "consola"
    assert elegir_modo([], entrada=lambda _: "") == "gui"
