"""Punto de entrada: DevTrack puede ejecutarse con interfaz gráfica o por consola."""
from __future__ import annotations

import argparse


def elegir_modo(argumentos: list[str] | None = None, entrada=input) -> str:
    """Devuelve "gui" o "consola".

    --gui y --consola fuerzan el modo; si no se indica ninguno, se pregunta al
    usuario (la opción por defecto es la interfaz gráfica).
    """
    parser = argparse.ArgumentParser(description="DevTrack: gestión de proyectos de software")
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--gui", action="store_true", help="abrir la interfaz gráfica")
    grupo.add_argument("--consola", action="store_true", help="usar la interfaz de consola")
    opciones = parser.parse_args(argumentos)
    if opciones.gui:
        return "gui"
    if opciones.consola:
        return "consola"
    respuesta = entrada("¿Cómo deseas ejecutar DevTrack?  1) Interfaz gráfica  2) Consola  [1]: ")
    return "consola" if respuesta.strip() == "2" else "gui"


def main() -> None:
    modo = elegir_modo()
    if modo == "gui":
        try:
            from devtrack.presentacion.gui import main_gui
        except ImportError:  # equipos sin Tkinter
            print("Tkinter no está disponible; se abrirá la consola.")
            modo = "consola"
        else:
            main_gui()
            return
    from devtrack.presentacion.consola import main as main_consola
    main_consola()


if __name__ == "__main__":
    main()
