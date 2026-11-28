"""Capa de presentación: interfaz gráfica con Tkinter y ttk.

Usa la misma capa de servicio que la consola. La interfaz no conoce los comandos,
la cadena de aprobación ni los decoradores: solo llama a ServicioProyectos y
muestra el resultado. Todo DevTrackError se informa con un cuadro de diálogo.
"""
from __future__ import annotations

import tkinter as tk
from datetime import date, timedelta
from tkinter import messagebox, ttk

from devtrack.creacionales.builder import DirectorProyecto, ProyectoBuilder
from devtrack.datos_demo import cargar_demo
from devtrack.dominio.modelos import EstadoTarea, Prioridad, Proyecto, Rol, Usuario
from devtrack.estructurales.notificaciones import canales_disponibles
from devtrack.excepciones import DevTrackError, ValidacionError
from devtrack.servicios.servicio_proyectos import ServicioProyectos

# ---------------- paleta y tipografía ----------------
LATERAL = "#1E293B"
LATERAL_HOVER = "#334155"
TEXTO_LATERAL = "#E2E8F0"
FONDO = "#F8FAFC"
TARJETA = "#FFFFFF"
BORDE = "#E2E8F0"
ACENTO = "#6366F1"
ACENTO_OSCURO = "#4F46E5"
ACENTO_SUAVE = "#C7D2FE"
EXITO = "#16A34A"
ERROR = "#DC2626"
ADVERTENCIA = "#F59E0B"
TEXTO = "#0F172A"
TEXTO_SUAVE = "#64748B"
FILA_ALTERNA = "#F1F5F9"

FUENTE = "Segoe UI"
F_TITULO = (FUENTE, 16, "bold")
F_SUBTITULO = (FUENTE, 12, "bold")
F_TEXTO = (FUENTE, 10)
F_NEGRITA = (FUENTE, 10, "bold")
F_PEQUENA = (FUENTE, 9)

COLOR_ROL = {
    Rol.LIDER: ACENTO,
    Rol.DESARROLLADOR: "#0EA5E9",
    Rol.QA: ADVERTENCIA,
    Rol.GERENTE: EXITO,
    Rol.CLIENTE: "#EC4899",
}

COLOR_ESTADO = {
    EstadoTarea.POR_HACER: TEXTO_SUAVE,
    EstadoTarea.EN_PROGRESO: "#2563EB",
    EstadoTarea.EN_REVISION: "#D97706",
    EstadoTarea.TERMINADA: EXITO,
}

COLOR_CANAL = {"IN-APP": ACENTO, "EMAIL": "#0EA5E9", "SMS": EXITO}

EXPLICACION_VISTA = {
    Rol.DESARROLLADOR: "Vista del desarrollador: muestra solo tus tareas, ordenadas por "
                       "prioridad y con sus horas estimadas.",
    Rol.LIDER: "Vista de trabajo: muestra tus tareas asignadas, ordenadas por prioridad.",
    Rol.GERENTE: "Vista de trabajo: muestra tus tareas asignadas, ordenadas por prioridad.",
    Rol.QA: "Vista de QA: muestra solo las tareas en revisión o terminadas, que son las que "
            "debes validar.",
    Rol.CLIENTE: "Vista del cliente: muestra el avance de cada hito, sin horas ni "
                 "responsables internos.",
}


def iniciales(nombre: str) -> str:
    return "".join(parte[0] for parte in nombre.split()[:2]).upper()


class AppGUI(tk.Tk):
    """Ventana principal. Solo necesita el servicio y la lista de usuarios."""

    def __init__(self, servicio: ServicioProyectos, usuarios: list[Usuario]) -> None:
        super().__init__()
        self.servicio = servicio
        self.usuarios = usuarios
        self.usuario: Usuario | None = None
        self.proyecto: Proyecto | None = None
        self._seccion = None
        self._botones_nav: dict[str, tk.Button] = {}
        self._resultado_aprobacion: tuple[list[str], bool] | None = None
        self._hitos_nuevos: list[tuple[str, int]] = []
        self._id_estado = None

        self.title("DevTrack — Gestión de Proyectos de Software")
        self.configure(bg=FONDO)
        self.minsize(980, 600)
        self._centrar(1200, 720)
        self._configurar_estilos()
        self.pantalla_login()

    # ======================= utilidades generales =======================
    def _centrar(self, ancho: int, alto: int) -> None:
        self.update_idletasks()
        # en pantallas pequeñas (o con escala de Windows alta) la ventana se ajusta
        ancho = min(ancho, self.winfo_screenwidth() - 40)
        alto = min(alto, self.winfo_screenheight() - 90)
        x = (self.winfo_screenwidth() - ancho) // 2
        y = max((self.winfo_screenheight() - alto) // 2 - 20, 0)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    def _configurar_estilos(self) -> None:
        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        estilo.configure(".", font=F_TEXTO, background=FONDO, foreground=TEXTO)
        estilo.configure("Treeview", rowheight=28, font=F_TEXTO, background=TARJETA,
                         fieldbackground=TARJETA, bordercolor=BORDE, borderwidth=0)
        estilo.configure("Treeview.Heading", font=F_NEGRITA, background=FONDO,
                         foreground=TEXTO, relief="flat", padding=(8, 6))
        estilo.map("Treeview", background=[("selected", ACENTO_SUAVE)],
                   foreground=[("selected", TEXTO)])
        estilo.map("Treeview.Heading", background=[("active", BORDE)])
        estilo.configure("Acento.Horizontal.TProgressbar", troughcolor=BORDE,
                         background=ACENTO, bordercolor=BORDE, lightcolor=ACENTO,
                         darkcolor=ACENTO, thickness=10)
        estilo.configure("TCombobox", padding=4)
        estilo.configure("TEntry", padding=4)
        estilo.configure("TSpinbox", padding=4)
        estilo.configure("Tarjeta.TCheckbutton", background=TARJETA, font=F_TEXTO)
        estilo.configure("Tarjeta.TRadiobutton", background=TARJETA, font=F_TEXTO)
        estilo.map("Tarjeta.TCheckbutton", background=[("active", TARJETA)])
        estilo.map("Tarjeta.TRadiobutton", background=[("active", TARJETA)])

    def _limpiar(self, contenedor: tk.Misc) -> None:
        for hijo in contenedor.winfo_children():
            hijo.destroy()

    def _boton(self, padre: tk.Misc, texto: str, comando, habilitado: bool = True,
               tipo: str = "primario") -> tk.Button:
        colores = {
            "primario": (ACENTO, "white", ACENTO_OSCURO),
            "secundario": (TARJETA, TEXTO, FILA_ALTERNA),
            "peligro": (ERROR, "white", "#B91C1C"),
        }
        fondo, texto_color, activo = colores[tipo]
        boton = tk.Button(padre, text=texto, command=comando, font=F_NEGRITA, bg=fondo,
                          fg=texto_color, activebackground=activo, activeforeground=texto_color,
                          relief="flat", bd=0, padx=14, pady=6, cursor="hand2",
                          highlightthickness=1 if tipo == "secundario" else 0,
                          highlightbackground=BORDE)
        if not habilitado:
            boton.configure(state="disabled", bg=BORDE if tipo == "secundario" else ACENTO_SUAVE,
                            disabledforeground="white" if tipo != "secundario" else TEXTO_SUAVE,
                            cursor="arrow")
        return boton

    def _tarjeta(self, padre: tk.Misc, titulo: str | None = None, **pack) -> tk.Frame:
        marco = tk.Frame(padre, bg=TARJETA, highlightthickness=1, highlightbackground=BORDE)
        marco.pack(fill=pack.pop("fill", "x"), expand=pack.pop("expand", False),
                   pady=pack.pop("pady", (0, 12)), **pack)
        interior = tk.Frame(marco, bg=TARJETA)
        interior.pack(fill="both", expand=True, padx=16, pady=12)
        if titulo:
            tk.Label(interior, text=titulo, font=F_SUBTITULO, bg=TARJETA, fg=TEXTO,
                     anchor="w").pack(fill="x", pady=(0, 8))
        return interior

    def _etiqueta(self, padre: tk.Misc, texto: str, **opciones) -> tk.Label:
        return tk.Label(padre, text=texto, bg=opciones.pop("bg", TARJETA),
                        fg=opciones.pop("fg", TEXTO_SUAVE), font=opciones.pop("font", F_TEXTO),
                        **opciones)

    def _tabla(self, padre: tk.Misc, columnas: list[str], anchos: dict[str, int] | None = None,
               alto: int = 8) -> ttk.Treeview:
        marco = tk.Frame(padre, bg=TARJETA)
        marco.pack(fill="both", expand=True)
        ids = [f"c{i}" for i in range(len(columnas))]
        tabla = ttk.Treeview(marco, columns=ids, show="headings", height=alto,
                             selectmode="browse")
        for ident, nombre in zip(ids, columnas):
            tabla.heading(ident, text=nombre, anchor="w")
            ancho = (anchos or {}).get(nombre, 140)
            tabla.column(ident, width=ancho, minwidth=50, anchor="w",
                         stretch=ancho >= 140)
        barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=barra.set)
        tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        tabla.tag_configure("alterna", background=FILA_ALTERNA)
        return tabla

    def _fila(self, tabla: ttk.Treeview, indice: int, valores, *etiquetas: str, iid=None) -> None:
        tags = list(etiquetas) + (["alterna"] if indice % 2 else [])
        tabla.insert("", "end", iid=iid, values=list(valores), tags=tags)

    def _puede(self, accion: str) -> bool:
        try:
            self.servicio.verificar_permiso(self.usuario, accion)
            return True
        except DevTrackError:
            return False

    def _estado(self, mensaje: str, color: str = EXITO) -> None:
        if not hasattr(self, "barra_estado") or not self.barra_estado.winfo_exists():
            return
        self.barra_estado.configure(text=f"  ✔ {mensaje}", fg=color)
        if self._id_estado:
            self.after_cancel(self._id_estado)
        self._id_estado = self.after(4000, lambda: self.barra_estado.winfo_exists()
                                     and self.barra_estado.configure(text=""))

    def _accion(self, funcion) -> bool:
        """Ejecuta una operación del servicio y muestra el resultado o el error."""
        try:
            mensaje = funcion()
        except DevTrackError as error:
            messagebox.showerror("DevTrack", str(error), parent=self)
            return False
        if mensaje:
            self._estado(str(mensaje))
        self._refrescar()
        return True

    # ======================= inicio de sesión =======================
    def pantalla_login(self) -> None:
        self._limpiar(self)
        self.usuario = None
        fondo = tk.Frame(self, bg=FONDO)
        fondo.pack(fill="both", expand=True)
        centro = tk.Frame(fondo, bg=FONDO)
        centro.place(relx=0.5, rely=0.47, anchor="center")

        tk.Label(centro, text="DevTrack", font=(FUENTE, 34, "bold"), bg=FONDO,
                 fg=ACENTO).pack()
        tk.Label(centro, text="Gestión de Proyectos de Desarrollo de Software",
                 font=(FUENTE, 13), bg=FONDO, fg=TEXTO).pack()
        tk.Label(centro, text=self.servicio.config.obtener("empresa", ""), font=F_TEXTO,
                 bg=FONDO, fg=TEXTO_SUAVE).pack(pady=(2, 26))
        tk.Label(centro, text="Selecciona un usuario para ingresar", font=F_NEGRITA,
                 bg=FONDO, fg=TEXTO).pack(pady=(0, 12))

        rejilla = tk.Frame(centro, bg=FONDO)
        rejilla.pack()
        for indice, usuario in enumerate(self.usuarios):
            self._tarjeta_usuario(rejilla, usuario).grid(row=indice // 3, column=indice % 3,
                                                         padx=10, pady=10)

    def _tarjeta_usuario(self, padre: tk.Misc, usuario: Usuario) -> tk.Frame:
        tarjeta = tk.Frame(padre, bg=TARJETA, highlightthickness=1, highlightbackground=BORDE,
                           width=250, height=92, cursor="hand2")
        tarjeta.pack_propagate(False)
        lienzo = tk.Canvas(tarjeta, width=52, height=52, bg=TARJETA, highlightthickness=0,
                           cursor="hand2")
        lienzo.create_oval(2, 2, 50, 50, fill=COLOR_ROL[usuario.rol], outline="")
        lienzo.create_text(26, 26, text=iniciales(usuario.nombre), fill="white",
                           font=(FUENTE, 13, "bold"))
        lienzo.pack(side="left", padx=(16, 12))
        textos = tk.Frame(tarjeta, bg=TARJETA, cursor="hand2")
        textos.pack(side="left", fill="y", pady=20)
        nombre = tk.Label(textos, text=usuario.nombre, font=F_NEGRITA, bg=TARJETA, fg=TEXTO,
                          anchor="w", cursor="hand2")
        nombre.pack(fill="x")
        rol = tk.Label(textos, text=usuario.rol.value, font=F_PEQUENA, bg=TARJETA,
                       fg=TEXTO_SUAVE, anchor="w", cursor="hand2")
        rol.pack(fill="x")

        def entrar(_evento=None, u=usuario):
            self.iniciar_sesion(u)

        def resaltar(activo: bool):
            tarjeta.configure(highlightbackground=ACENTO if activo else BORDE)

        for widget in (tarjeta, lienzo, textos, nombre, rol):
            widget.bind("<Button-1>", entrar)
            widget.bind("<Enter>", lambda _e: resaltar(True))
            widget.bind("<Leave>", lambda _e: resaltar(False))
        return tarjeta

    def iniciar_sesion(self, usuario: Usuario) -> None:
        self.usuario = usuario
        propios = self.servicio.proyectos_de(usuario)
        if self.proyecto is None or self.proyecto not in propios:
            self.proyecto = propios[0] if propios else None
        self.pantalla_principal()

    # ======================= pantalla principal =======================
    def pantalla_principal(self) -> None:
        self._limpiar(self)
        self._botones_nav.clear()

        lateral = tk.Frame(self, bg=LATERAL, width=240)
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)
        self._construir_lateral(lateral)

        derecha = tk.Frame(self, bg=FONDO)
        derecha.pack(side="left", fill="both", expand=True)
        self.cabecera = tk.Frame(derecha, bg=TARJETA, highlightthickness=1,
                                 highlightbackground=BORDE)
        self.cabecera.pack(fill="x")
        self.area = tk.Frame(derecha, bg=FONDO)
        self.area.pack(fill="both", expand=True, padx=24, pady=(16, 8))
        self.barra_estado = tk.Label(derecha, text="", bg=FONDO, fg=EXITO, font=F_NEGRITA,
                                     anchor="w")
        self.barra_estado.pack(fill="x", padx=24, pady=(0, 8))

        self._mostrar("Tablero")

    def _construir_lateral(self, lateral: tk.Frame) -> None:
        tk.Label(lateral, text="DevTrack", font=(FUENTE, 20, "bold"), bg=LATERAL,
                 fg="white", anchor="w").pack(fill="x", padx=20, pady=(20, 14))

        perfil = tk.Frame(lateral, bg=LATERAL)
        perfil.pack(fill="x", padx=20, pady=(0, 14))
        lienzo = tk.Canvas(perfil, width=40, height=40, bg=LATERAL, highlightthickness=0)
        lienzo.create_oval(1, 1, 39, 39, fill=COLOR_ROL[self.usuario.rol], outline="")
        lienzo.create_text(20, 20, text=iniciales(self.usuario.nombre), fill="white",
                           font=(FUENTE, 11, "bold"))
        lienzo.pack(side="left")
        datos = tk.Frame(perfil, bg=LATERAL)
        datos.pack(side="left", padx=10)
        tk.Label(datos, text=self.usuario.nombre, font=F_NEGRITA, bg=LATERAL, fg="white",
                 anchor="w").pack(fill="x")
        tk.Label(datos, text=self.usuario.rol.value, font=F_PEQUENA, bg=LATERAL,
                 fg="#94A3B8", anchor="w").pack(fill="x")

        tk.Label(lateral, text="PROYECTO", font=(FUENTE, 8, "bold"), bg=LATERAL,
                 fg="#94A3B8", anchor="w").pack(fill="x", padx=20)
        self.combo_proyecto = ttk.Combobox(lateral, state="readonly", font=F_TEXTO)
        self.combo_proyecto.pack(fill="x", padx=20, pady=(4, 18))
        self.combo_proyecto.bind("<<ComboboxSelected>>", self._cambiar_proyecto)
        self._actualizar_combo_proyectos()

        secciones = ["Tablero", "Tareas", "Hitos y aprobación", "Nuevo proyecto",
                     "Notificaciones", "Auditoría", "Configuración"]
        for nombre in secciones:
            boton = tk.Button(lateral, text=f"   {nombre}", anchor="w", font=F_TEXTO,
                              bg=LATERAL, fg=TEXTO_LATERAL, activebackground=LATERAL_HOVER,
                              activeforeground="white", relief="flat", bd=0, pady=9,
                              cursor="hand2", command=lambda n=nombre: self._mostrar(n))
            boton.pack(fill="x", padx=12, pady=1)
            self._botones_nav[nombre] = boton

        tk.Button(lateral, text="   Cerrar sesión", anchor="w", font=F_TEXTO, bg=LATERAL,
                  fg="#FCA5A5", activebackground=LATERAL_HOVER, activeforeground="white",
                  relief="flat", bd=0, pady=9, cursor="hand2",
                  command=self.pantalla_login).pack(side="bottom", fill="x", padx=12, pady=16)

    def _actualizar_combo_proyectos(self) -> None:
        propios = self.servicio.proyectos_de(self.usuario)
        self._proyectos_combo = propios or list(self.servicio.proyectos.values())
        self.combo_proyecto["values"] = [p.nombre for p in self._proyectos_combo]
        if self.proyecto is not None:
            self.combo_proyecto.set(self.proyecto.nombre)

    def _cambiar_proyecto(self, _evento=None) -> None:
        indice = self.combo_proyecto.current()
        if indice >= 0:
            self.proyecto = self._proyectos_combo[indice]
            self._resultado_aprobacion = None
            self._refrescar()

    def _construir_cabecera(self) -> None:
        self._limpiar(self.cabecera)
        interior = tk.Frame(self.cabecera, bg=TARJETA)
        interior.pack(fill="x", padx=24, pady=14)
        if self.proyecto is None:
            tk.Label(interior, text="Sin proyecto seleccionado", font=F_TITULO, bg=TARJETA,
                     fg=TEXTO).pack(anchor="w")
            return
        izquierda = tk.Frame(interior, bg=TARJETA)
        izquierda.pack(side="left")
        tk.Label(izquierda, text=self.proyecto.nombre, font=F_TITULO, bg=TARJETA,
                 fg=TEXTO).pack(anchor="w")
        tk.Label(izquierda, text=f"Cliente: {self.proyecto.cliente}   ·   "
                                 f"{self.proyecto.metodologia}   ·   "
                                 f"Fin: {self.proyecto.fecha_fin.strftime('%d/%m/%Y')}",
                 font=F_TEXTO, bg=TARJETA, fg=TEXTO_SUAVE).pack(anchor="w")
        derecha = tk.Frame(interior, bg=TARJETA)
        derecha.pack(side="right")
        avance = self.proyecto.avance()
        tk.Label(derecha, text=f"Avance del proyecto: {avance}%", font=F_NEGRITA, bg=TARJETA,
                 fg=TEXTO).pack(anchor="e")
        barra = ttk.Progressbar(derecha, length=260, maximum=100, value=avance,
                                style="Acento.Horizontal.TProgressbar")
        barra.pack(anchor="e", pady=(6, 0))

    def _mostrar(self, seccion: str) -> None:
        if seccion != self._seccion:
            self._resultado_aprobacion = None
        self._seccion = seccion
        for nombre, boton in self._botones_nav.items():
            activo = nombre == seccion
            boton.configure(bg=ACENTO if activo else LATERAL,
                            fg="white" if activo else TEXTO_LATERAL,
                            font=F_NEGRITA if activo else F_TEXTO)
        self._refrescar()

    def _refrescar(self) -> None:
        self._construir_cabecera()
        self._limpiar(self.area)
        constructores = {
            "Tablero": self.seccion_tablero,
            "Tareas": self.seccion_tareas,
            "Hitos y aprobación": self.seccion_hitos,
            "Nuevo proyecto": self.seccion_nuevo_proyecto,
            "Notificaciones": self.seccion_notificaciones,
            "Auditoría": self.seccion_auditoria,
            "Configuración": self.seccion_configuracion,
        }
        necesita_proyecto = self._seccion in ("Tablero", "Tareas", "Hitos y aprobación")
        if necesita_proyecto and self.proyecto is None:
            tarjeta = self._tarjeta(self.area, "Sin proyecto")
            self._etiqueta(tarjeta, "Selecciona un proyecto en la barra lateral o crea uno "
                                    "nuevo.").pack(anchor="w")
            return
        constructores[self._seccion]()

    def _encabezado_seccion(self, titulo: str, descripcion: str) -> None:
        tk.Label(self.area, text=titulo, font=F_TITULO, bg=FONDO, fg=TEXTO,
                 anchor="w").pack(fill="x")
        tk.Label(self.area, text=descripcion, font=F_TEXTO, bg=FONDO, fg=TEXTO_SUAVE,
                 anchor="w", justify="left", wraplength=880).pack(fill="x", pady=(2, 12))

    # ======================= 1. Tablero (Adapter) =======================
    def seccion_tablero(self) -> None:
        vista = self.servicio.vista_para(self.usuario, self.proyecto)
        self._encabezado_seccion("Tablero", EXPLICACION_VISTA[self.usuario.rol])
        tarjeta = self._tarjeta(self.area, vista.titulo(), fill="both", expand=True)
        columnas = vista.columnas()
        anchos = {c: 90 for c in columnas if c in ("#", "Prioridad", "Horas", "Avance")}
        tabla = self._tabla(tarjeta, columnas, anchos, alto=12)
        filas = vista.filas()
        for indice, fila in enumerate(filas):
            self._fila(tabla, indice, fila)
        if not filas:
            self._etiqueta(tarjeta, "No hay elementos para mostrar en esta vista.").pack(
                anchor="w", pady=(8, 0))

    # ======================= 2. Tareas (Command) =======================
    def seccion_tareas(self) -> None:
        self._encabezado_seccion(
            "Tareas", "Cada acción se guarda como un comando: puedes deshacerla, rehacerla "
                      "y queda registrada en la auditoría.")
        puede_gestionar = self._puede("gestionar_tareas")
        puede_mover = self._puede("mover_tareas")
        proyecto = self.proyecto

        formulario = self._tarjeta(self.area, "Nueva tarea")
        fila = tk.Frame(formulario, bg=TARJETA)
        fila.pack(fill="x")
        campos = [("Título", 30), ("Prioridad", 10), ("Horas", 6), ("Responsable", 18),
                  ("Hito", 14)]
        widgets: dict[str, tk.Widget] = {}
        for columna, (nombre, ancho) in enumerate(campos):
            self._etiqueta(fila, nombre, font=F_PEQUENA).grid(row=0, column=columna, sticky="w",
                                                               padx=(0, 10))
        widgets["Título"] = ttk.Entry(fila, width=30)
        widgets["Prioridad"] = ttk.Combobox(fila, state="readonly", width=10,
                                            values=[p.name.capitalize() for p in Prioridad])
        widgets["Prioridad"].set("Media")
        maximo = int(self.servicio.config.obtener("max_horas_por_tarea", 40))
        widgets["Horas"] = ttk.Spinbox(fila, from_=0, to=maximo * 2, width=6)
        widgets["Horas"].set(4)
        responsables = [m for m in proyecto.equipo if m.rol in (Rol.DESARROLLADOR, Rol.LIDER)]
        widgets["Responsable"] = ttk.Combobox(fila, state="readonly", width=18,
                                              values=[m.nombre for m in responsables])
        if responsables:
            widgets["Responsable"].current(0)
        hitos = ["(sin hito)", *[h.nombre for h in proyecto.hitos]]
        widgets["Hito"] = ttk.Combobox(fila, state="readonly", width=14, values=hitos)
        widgets["Hito"].current(1 if len(hitos) > 1 else 0)
        for columna, (nombre, _) in enumerate(campos):
            widgets[nombre].grid(row=1, column=columna, sticky="w", padx=(0, 10), pady=(2, 0))

        def crear():
            try:
                horas = float(widgets["Horas"].get().replace(",", "."))
            except ValueError:
                messagebox.showerror("DevTrack", "Las horas deben ser un número.", parent=self)
                return
            indice = widgets["Responsable"].current()
            responsable = responsables[indice] if indice >= 0 else None
            hito = widgets["Hito"].get()
            self._accion(lambda: self.servicio.crear_tarea(
                self.usuario, proyecto, widgets["Título"].get().strip(),
                Prioridad[widgets["Prioridad"].get().upper()], horas, responsable,
                None if hito == "(sin hito)" else hito))

        self._boton(fila, "Crear", crear, puede_gestionar).grid(row=1, column=len(campos),
                                                                 sticky="w", pady=(2, 0))
        if not puede_gestionar:
            self._etiqueta(formulario, f"Tu rol ({self.usuario.rol.value}) no puede crear ni "
                                       f"eliminar tareas.", fg=ADVERTENCIA,
                           font=F_PEQUENA).pack(anchor="w", pady=(8, 0))

        lista = self._tarjeta(self.area, f"Tareas del proyecto ({len(proyecto.tareas)})",
                              fill="both", expand=True)
        acciones = tk.Frame(lista, bg=TARJETA)
        acciones.pack(fill="x", side="bottom", pady=(10, 0))
        tabla = self._tabla(lista, ["#", "Título", "Estado", "Prioridad", "Responsable", "Horas"],
                            {"#": 50, "Estado": 120, "Prioridad": 90, "Horas": 70}, alto=6)
        for estado, color in COLOR_ESTADO.items():
            tabla.tag_configure(estado.name, foreground=color)
        for indice, tarea in enumerate(proyecto.tareas):
            self._fila(tabla, indice, [tarea.id, tarea.titulo, tarea.estado.value,
                                       tarea.prioridad.name.capitalize(),
                                       tarea.responsable.nombre if tarea.responsable else "—",
                                       f"{tarea.horas_estimadas:g}"],
                       tarea.estado.name, iid=str(tarea.id))

        def seleccionada() -> int | None:
            seleccion = tabla.selection()
            if not seleccion:
                messagebox.showwarning("DevTrack", "Selecciona una tarea de la tabla.",
                                       parent=self)
                return None
            return int(seleccion[0])

        def mover():
            tarea_id = seleccionada()
            if tarea_id is not None:
                estado = list(EstadoTarea)[combo_estado.current()]
                self._accion(lambda: self.servicio.mover_tarea(self.usuario, proyecto, tarea_id,
                                                               estado))

        def eliminar():
            tarea_id = seleccionada()
            if tarea_id is not None and messagebox.askyesno(
                    "DevTrack", f"¿Eliminar la tarea #{tarea_id}? Podrás deshacerlo.",
                    parent=self):
                self._accion(lambda: self.servicio.eliminar_tarea(self.usuario, proyecto,
                                                                  tarea_id))

        self._boton(acciones, "Mover a →", mover, puede_mover).pack(side="left")
        combo_estado = ttk.Combobox(acciones, state="readonly", width=14,
                                    values=[e.value for e in EstadoTarea])
        combo_estado.current(2)
        combo_estado.pack(side="left", padx=(6, 16))
        self._boton(acciones, "Eliminar", eliminar, puede_gestionar, "peligro").pack(side="left")
        self._boton(acciones, "↷ Rehacer",
                    lambda: self._accion(lambda: self.servicio.rehacer(self.usuario)),
                    tipo="secundario").pack(side="right")
        self._boton(acciones, "↶ Deshacer",
                    lambda: self._accion(lambda: self.servicio.deshacer(self.usuario)),
                    tipo="secundario").pack(side="right", padx=(0, 8))

    # ======================= 3. Hitos y aprobación (Chain) =======================
    def seccion_hitos(self) -> None:
        self._encabezado_seccion(
            "Hitos y aprobación", "La solicitud pasa en orden por el líder técnico, el gerente "
                                  "y el cliente. Si uno rechaza, la cadena se detiene.")
        proyecto = self.proyecto
        tarjeta_hitos = self._tarjeta(self.area, "Hitos del proyecto")
        tabla = self._tabla(tarjeta_hitos, ["Hito", "Fecha límite", "Estado", "Avance"],
                            {"Avance": 90}, alto=3)
        tabla.tag_configure("Aprobado", foreground=EXITO)
        tabla.tag_configure("Rechazado", foreground=ERROR)
        tabla.tag_configure("En aprobación", foreground=ADVERTENCIA)
        for indice, hito in enumerate(proyecto.hitos):
            tareas = proyecto.tareas_de_hito(hito)
            terminadas = sum(1 for t in tareas if t.estado is EstadoTarea.TERMINADA)
            avance = f"{round(terminadas * 100 / len(tareas))}%" if tareas else "—"
            self._fila(tabla, indice, [hito.nombre, hito.fecha_limite.strftime("%d/%m/%Y"),
                                       hito.estado.value, avance], hito.estado.value)

        inferior = tk.Frame(self.area, bg=FONDO)
        inferior.pack(fill="both", expand=True)
        formulario = self._tarjeta(inferior, "Solicitar aprobación", side="left", fill="y",
                                   padx=(0, 12))
        puede = self._puede("solicitar_aprobacion")
        self._etiqueta(formulario, "Hito", font=F_PEQUENA).pack(anchor="w")
        combo_hito = ttk.Combobox(formulario, state="readonly", width=26,
                                  values=[h.nombre for h in proyecto.hitos])
        if proyecto.hitos:
            combo_hito.current(0)
        combo_hito.pack(anchor="w", pady=(2, 10))
        self._etiqueta(formulario, "Costo ejecutado (S/)", font=F_PEQUENA).pack(anchor="w")
        costo = ttk.Entry(formulario, width=28)
        costo.insert(0, "5000")
        costo.pack(anchor="w", pady=(2, 10))
        conformidad = tk.BooleanVar(value=True)
        ttk.Checkbutton(formulario, text="El cliente dio su conformidad", variable=conformidad,
                        style="Tarjeta.TCheckbutton").pack(anchor="w", pady=(0, 12))

        def solicitar():
            nombre = combo_hito.get()
            if not nombre:
                return
            try:
                monto = float(costo.get().replace(",", "."))
            except ValueError:
                messagebox.showerror("DevTrack", "El costo debe ser un número.", parent=self)
                return
            try:
                hito = proyecto.buscar_hito(nombre)
                previos = len(hito.historial_aprobacion)
                aprobado = self.servicio.aprobar_hito(self.usuario, proyecto, nombre, monto,
                                                      conformidad.get())
            except DevTrackError as error:
                messagebox.showerror("DevTrack", str(error), parent=self)
                return
            self._resultado_aprobacion = (hito.historial_aprobacion[previos:], aprobado)
            self._estado(f"Hito '{nombre}' {'aprobado' if aprobado else 'rechazado'}",
                         EXITO if aprobado else ERROR)
            self._refrescar()

        self._boton(formulario, "Solicitar aprobación", solicitar, puede).pack(anchor="w")
        if not puede:
            self._etiqueta(formulario, "Solo el líder técnico o el gerente\npueden solicitar "
                                       "aprobaciones.", fg=ADVERTENCIA, font=F_PEQUENA,
                           justify="left").pack(anchor="w", pady=(8, 0))

        resultado = self._tarjeta(inferior, "Resultado de la cadena", side="left", fill="both",
                                  expand=True)
        if self._resultado_aprobacion is None:
            self._etiqueta(resultado, "Aquí verás la decisión de cada aprobador.").pack(
                anchor="w")
            return
        pasos, aprobado = self._resultado_aprobacion
        for paso in pasos:
            ok = "APROBÓ" in paso
            tk.Label(resultado, text=f"{'✔' if ok else '✖'}  {paso}", bg=TARJETA,
                     fg=EXITO if ok else ERROR, font=F_TEXTO, anchor="w", justify="left",
                     wraplength=520).pack(fill="x", pady=3)
        tk.Label(resultado, text="Hito APROBADO" if aprobado else "Hito RECHAZADO",
                 bg=EXITO if aprobado else ERROR, fg="white", font=F_NEGRITA, padx=12,
                 pady=4).pack(anchor="w", pady=(12, 0))

    # ======================= 4. Nuevo proyecto (Builder) =======================
    def seccion_nuevo_proyecto(self) -> None:
        self._encabezado_seccion(
            "Nuevo proyecto", "El proyecto se arma paso a paso con el Builder, que valida todos "
                              "los datos al final. Las plantillas Scrum y MVP usan el Director.")
        puede = self._puede("crear_proyecto")
        contenedor = tk.Frame(self.area, bg=FONDO)
        contenedor.pack(fill="both", expand=True)
        datos = self._tarjeta(contenedor, "Datos generales", side="left", fill="both",
                              expand=True, padx=(0, 12))

        def campo(padre, texto, valor="", ancho=34):
            self._etiqueta(padre, texto, font=F_PEQUENA).pack(anchor="w")
            entrada = ttk.Entry(padre, width=ancho)
            entrada.insert(0, valor)
            entrada.pack(anchor="w", pady=(2, 8))
            return entrada

        nombre = campo(datos, "Nombre del proyecto")
        cliente = campo(datos, "Cliente")
        presupuesto = campo(datos, "Presupuesto (S/)", "30000")

        self._etiqueta(datos, "Plantilla", font=F_PEQUENA).pack(anchor="w")
        plantilla = tk.StringVar(value="scrum")
        opciones = tk.Frame(datos, bg=TARJETA)
        opciones.pack(anchor="w", pady=(2, 8))
        detalle = tk.Frame(datos, bg=TARJETA)
        detalle.pack(fill="x")
        sprints = tk.StringVar(value="4")
        semanas = tk.StringVar(value="8")
        metodologia = tk.StringVar(value="Kanban")

        def dibujar_detalle(*_):
            self._limpiar(detalle)
            tipo = plantilla.get()
            if tipo == "scrum":
                self._etiqueta(detalle, "Número de sprints (2 semanas cada uno)",
                               font=F_PEQUENA).pack(anchor="w")
                ttk.Spinbox(detalle, from_=1, to=12, width=6, textvariable=sprints).pack(
                    anchor="w", pady=(2, 0))
            elif tipo == "mvp":
                self._etiqueta(detalle, "MVP: 6 semanas, hitos de análisis, desarrollo y entrega, "
                                        "y presupuesto estándar de la configuración.", font=F_PEQUENA).pack(anchor="w")
            else:
                fila = tk.Frame(detalle, bg=TARJETA)
                fila.pack(anchor="w")
                self._etiqueta(fila, "Semanas", font=F_PEQUENA).grid(row=0, column=0,
                                                                     sticky="w")
                self._etiqueta(fila, "Metodología", font=F_PEQUENA).grid(row=0, column=1,
                                                                         sticky="w", padx=10)
                ttk.Spinbox(fila, from_=1, to=104, width=6, textvariable=semanas).grid(
                    row=1, column=0, sticky="w")
                ttk.Entry(fila, width=16, textvariable=metodologia).grid(row=1, column=1,
                                                                         sticky="w", padx=10)
                self._etiqueta(detalle, "Hitos (nombre y semana en que vence)",
                               font=F_PEQUENA).pack(anchor="w", pady=(8, 0))
                fila_hito = tk.Frame(detalle, bg=TARJETA)
                fila_hito.pack(anchor="w", pady=(2, 4))
                nombre_hito = ttk.Entry(fila_hito, width=18)
                nombre_hito.pack(side="left")
                semana_hito = ttk.Spinbox(fila_hito, from_=1, to=104, width=5)
                semana_hito.set(4)
                semana_hito.pack(side="left", padx=6)
                lista = tk.Listbox(detalle, height=3, width=34, font=F_TEXTO, relief="flat",
                                   highlightthickness=1, highlightbackground=BORDE)

                def agregar_hito():
                    texto = nombre_hito.get().strip()
                    try:
                        semana = int(semana_hito.get())
                    except ValueError:
                        return
                    if texto:
                        self._hitos_nuevos.append((texto, semana))
                        nombre_hito.delete(0, "end")
                        lista.insert("end", f"{texto}  ·  semana {semana}")

                self._boton(fila_hito, "+ Hito", agregar_hito, tipo="secundario").pack(
                    side="left")
                lista.pack(anchor="w")
                for texto, semana in self._hitos_nuevos:
                    lista.insert("end", f"{texto}  ·  semana {semana}")

        for valor, texto in (("scrum", "Scrum"), ("mvp", "MVP"),
                             ("personalizado", "Personalizado")):
            ttk.Radiobutton(opciones, text=texto, value=valor, variable=plantilla,
                            style="Tarjeta.TRadiobutton", command=dibujar_detalle).pack(
                side="left", padx=(0, 14))
        self._hitos_nuevos = []
        dibujar_detalle()

        equipo = self._tarjeta(contenedor, "Equipo", side="left", fill="both")
        miembros: list[tuple[Usuario, tk.BooleanVar]] = []
        for usuario in self.usuarios:
            variable = tk.BooleanVar(value=True)
            ttk.Checkbutton(equipo, text=f"{usuario.nombre}  ({usuario.rol.value})",
                            variable=variable, style="Tarjeta.TCheckbutton").pack(anchor="w",
                                                                                  pady=2)
            miembros.append((usuario, variable))

        def construir():
            try:
                monto = float(presupuesto.get().replace(",", ".") or 0)
            except ValueError:
                messagebox.showerror("DevTrack", "El presupuesto debe ser un número.",
                                     parent=self)
                return

            def crear():
                self.servicio.verificar_permiso(self.usuario, "crear_proyecto")
                builder = ProyectoBuilder()
                for usuario, variable in miembros:
                    if variable.get():
                        builder.agregar_miembro(usuario)
                builder.con_presupuesto(monto)
                hoy = date.today()
                tipo = plantilla.get()
                if tipo == "scrum":
                    try:
                        cantidad = int(sprints.get())
                    except ValueError:
                        raise ValidacionError("El número de sprints debe ser un entero.")
                    proyecto = DirectorProyecto(builder).construir_proyecto_scrum(
                        nombre.get().strip(), cliente.get().strip(), hoy, cantidad)
                elif tipo == "mvp":
                    proyecto = DirectorProyecto(builder).construir_mvp(
                        nombre.get().strip(), cliente.get().strip(), hoy)
                else:
                    try:
                        total = int(semanas.get())
                    except ValueError:
                        raise ValidacionError("Las semanas deben ser un número entero.")
                    builder.con_nombre(nombre.get().strip()).para_cliente(cliente.get().strip())
                    builder.con_fechas(hoy, hoy + timedelta(weeks=total))
                    builder.con_metodologia(metodologia.get().strip() or "Kanban")
                    for texto, semana in self._hitos_nuevos:
                        builder.agregar_hito(texto, hoy + timedelta(weeks=semana))
                    proyecto = builder.build()
                self.servicio.registrar_proyecto(self.usuario, proyecto)
                self.proyecto = proyecto
                self._hitos_nuevos = []
                return (f"Proyecto '{proyecto.nombre}' creado con {len(proyecto.hitos)} hitos "
                        f"(fin: {proyecto.fecha_fin.strftime('%d/%m/%Y')})")

            if self._accion(crear):
                self._actualizar_combo_proyectos()
                self._mostrar("Tablero")

        self._boton(datos, "Construir proyecto", construir, puede).pack(anchor="w",
                                                                        pady=(12, 0))
        if not puede:
            self._etiqueta(datos, "Solo el líder técnico o el gerente pueden crear proyectos.",
                           fg=ADVERTENCIA, font=F_PEQUENA).pack(anchor="w", pady=(6, 0))

    # ======================= 5. Notificaciones (Decorator) =======================
    def seccion_notificaciones(self) -> None:
        self._encabezado_seccion(
            "Notificaciones", "Cada aviso sale por la aplicación y por los canales extra que "
                              "eligió cada usuario (correo o SMS), apilados como decoradores.")
        registros = list(reversed(self.servicio.registro_notificaciones))
        tarjeta = self._tarjeta(self.area, f"Notificaciones enviadas ({len(registros)})",
                                fill="both", expand=True)
        tabla = self._tabla(tarjeta, ["Canal", "Detalle"], {"Canal": 90, "Detalle": 700},
                            alto=14)
        for canal, color in COLOR_CANAL.items():
            tabla.tag_configure(canal, foreground=color)
        for indice, registro in enumerate(registros):
            canal = registro[1:].split("]")[0].split(" ")[0].upper()
            detalle = registro.split("]", 1)[-1].strip()
            destino = registro[1:].split("]")[0]
            if "→" in destino:
                detalle = f"{destino.split('→')[1].strip()}: {detalle}"
            self._fila(tabla, indice, [canal, detalle], canal)
        if not registros:
            self._etiqueta(tarjeta, "Aún no se han enviado notificaciones. Mueve una tarea a "
                                    "revisión para generar una.").pack(anchor="w", pady=(8, 0))

    # ======================= 6. Auditoría (Command) =======================
    def seccion_auditoria(self) -> None:
        self._encabezado_seccion(
            "Auditoría", "Registro de cada comando ejecutado, deshecho o rehecho, con fecha y "
                         "usuario.")
        registros = self.servicio.auditoria()
        tarjeta = self._tarjeta(self.area, f"Acciones registradas ({len(registros)})",
                                fill="both", expand=True)
        tabla = self._tabla(tarjeta, ["Registro"], {"Registro": 800}, alto=14)
        for indice, registro in enumerate(reversed(registros)):
            self._fila(tabla, indice, [registro])
        if not registros:
            self._etiqueta(tarjeta, "Todavía no hay acciones registradas.").pack(anchor="w",
                                                                                 pady=(8, 0))

    # ======================= 7. Configuración (Singleton) =======================
    def seccion_configuracion(self) -> None:
        self._encabezado_seccion(
            "Configuración", "Esta configuración es única para todo el sistema (Singleton): "
                             "un cambio aquí se aplica a todos los usuarios y módulos.")
        config = self.servicio.config
        contenedor = tk.Frame(self.area, bg=FONDO)
        contenedor.pack(fill="both", expand=True)
        valores = self._tarjeta(contenedor, "Parámetros globales", side="left", fill="both",
                                expand=True, padx=(0, 12))
        tabla = self._tabla(valores, ["Clave", "Valor"], {"Clave": 220, "Valor": 300}, alto=8)
        for indice, (clave, valor) in enumerate(config.como_diccionario().items()):
            texto = ", ".join(valor) if isinstance(valor, list) else str(valor)
            self._fila(tabla, indice, [clave, texto])

        canales = self._tarjeta(contenedor, "Canales globales de notificación", side="left",
                                fill="y")
        self._etiqueta(canales, "Todos los usuarios recibirán los avisos\npor estos canales.",
                       justify="left", font=F_PEQUENA).pack(anchor="w", pady=(0, 8))
        actuales = config.obtener("canales_notificacion", [])
        variables: dict[str, tk.BooleanVar] = {}
        for canal in canales_disponibles():
            variables[canal] = tk.BooleanVar(value=canal in actuales)
            ttk.Checkbutton(canales, text=canal.upper(), variable=variables[canal],
                            style="Tarjeta.TCheckbutton").pack(anchor="w", pady=2)

        def guardar():
            elegidos = [canal for canal, variable in variables.items() if variable.get()]
            if not elegidos:
                messagebox.showerror("DevTrack", "Selecciona al menos un canal.", parent=self)
                return
            config.establecer("canales_notificacion", elegidos)
            self._estado("Configuración actualizada para todo el sistema")
            self._refrescar()

        self._boton(canales, "Guardar", guardar).pack(anchor="w", pady=(12, 0))


def main_gui() -> None:
    servicio, usuarios = cargar_demo()
    AppGUI(servicio, usuarios).mainloop()


if __name__ == "__main__":
    main_gui()
