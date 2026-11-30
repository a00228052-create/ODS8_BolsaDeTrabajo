"""Ventana 3: compara profesionales y presupuestos en tarjetas."""
import tkinter as tk
from tkinter import ttk, messagebox
from ..core import datos, perfiles
from .diseno import Boton, Icono, Superficie, Texto, fuente, marco, paleta
from .tarjetas import ListaTarjetas, TarjetaSeleccionable, vincular_scroll
from .win_form import open_win_form
from .ui import cerrar_vista, crear_ventana, aviso_error, notificar_cambio, dinero


def open_win_list(parent, categoria=None):
    win = crear_ventana(parent, "Buscar servicio", 1160, 780)
    frame = marco(win)
    frame.pack(fill="both", expand=True, padx=24, pady=18)
    titulo = marco(frame)
    titulo.pack(fill="x", pady=(0, 14))
    Texto(titulo, "Elige quién te ayuda", 25, negrita=True).pack(side="left")
    Texto(titulo, "CATÁLOGO DE EJEMPLO", 8, "muted", negrita=True).pack(side="right")
    Texto(frame, "Compara tarifas para el mismo trabajo. Tú eliges antes de solicitar una cotización.",
          10, "muted", wraplength=950).pack(anchor="w", pady=(0, 16))
    filtros = marco(frame)
    filtros.pack(fill="x")
    filtros.columnconfigure(0, weight=1)
    filtros.columnconfigure(1, weight=2)
    Texto(filtros, "¿Qué necesitas?", 9, negrita=True).grid(row=0, column=0, sticky="w")
    Texto(filtros, "Busca por nombre o zona", 9, negrita=True).grid(row=0, column=1, sticky="w")
    filtro = ttk.Combobox(filtros, state="readonly", width=20)
    filtro.grid(row=1, column=0, sticky="ew", padx=(0, 10), pady=(6, 12))
    busqueda = tk.StringVar()
    entrada = ttk.Entry(filtros, textvariable=busqueda)
    entrada.grid(row=1, column=1, sticky="ew", padx=(0, 10), pady=(6, 12))
    solo_disponibles = tk.BooleanVar(value=False)
    ttk.Checkbutton(filtros, text="Solo disponibles", variable=solo_disponibles,
                    command=lambda: cargar_lista()).grid(row=1, column=2, sticky="w", pady=(6, 12))
    opciones = marco(frame)
    opciones.pack(fill="x", pady=(0, 14))
    favoritos = tk.BooleanVar(value=False)
    ttk.Checkbutton(opciones, text="Mis favoritos", variable=favoritos,
                    command=lambda: cargar_lista()).pack(side="left")
    preferencia_busqueda = getattr(win._root(), '_preferencia_busqueda', None) or {}
    modalidad = tk.StringVar(value=preferencia_busqueda.get('modalidad', 'hora'))
    ttk.Radiobutton(opciones, text="Por hora", value="hora", variable=modalidad,
                    command=lambda: cargar_lista()).pack(side="left", padx=(16, 8))
    ttk.Radiobutton(opciones, text="Por servicio", value="servicio", variable=modalidad,
                    command=lambda: cargar_lista()).pack(side="left")
    Texto(opciones, "Horas estimadas", 9, "muted").pack(side="left", padx=(16, 6))
    horas = tk.StringVar(value=str(preferencia_busqueda.get('horas', 2)))
    duracion = ttk.Spinbox(opciones, textvariable=horas, from_=0.5, to=12, increment=.5, width=5,
                          command=lambda: cargar_lista())
    duracion.pack(side="left")
    duracion.bind("<Return>", lambda e: cargar_lista())
    duracion.bind("<FocusOut>", lambda e: cargar_lista())
    orden = ttk.Combobox(opciones, state="readonly",
                        values=["Menor precio", "Nombre", "Disponibilidad", "Opiniones locales"], width=17)
    orden.current(0)
    orden.pack(side="right")
    Boton(opciones, "Restablecer filtros", lambda: restablecer()).pack(side="right", padx=8)

    pie = marco(frame)
    pie.pack(side="bottom", fill="x", pady=(12, 0))
    Boton(pie, "Seleccionar trabajador", lambda: seleccionar_trabajador()).pack(side="left")
    Boton(pie, "Solicitar servicio", lambda: solicitar_servicio(), principal=True).pack(side="left", padx=8)
    Boton(pie, "Cerrar", lambda: cerrar_vista(win)).pack(side="right")
    cantidad = Texto(frame, "", 9, "muted")
    cantidad.pack(side="bottom", anchor="w", pady=(8, 0))
    cuerpo = marco(frame)
    cuerpo.pack(fill="both", expand=True)
    perfil = Superficie(cuerpo, padding=18, width=280)
    perfil.pack(side="right", fill="y", padx=(16, 0))
    perfil.pack_propagate(False)
    acciones_perfil = marco(perfil.cuerpo, "surface")
    acciones_perfil.pack(side="bottom", fill="x", pady=(8, 0))
    perfil_btn = Boton(acciones_perfil, "Ver perfil y opiniones", lambda: ver_perfil())
    perfil_btn.pack(fill="x", pady=(0, 8))
    favorito_btn = Boton(acciones_perfil, "Guardar favorito", lambda: cambiar_favorito())
    favorito_btn.pack(fill="x")
    area_perfil = marco(perfil.cuerpo, "surface")
    area_perfil.pack(fill="both", expand=True)
    scroll_perfil = tk.Canvas(area_perfil, bg=paleta(perfil)["surface"], highlightthickness=0, width=220)
    scroll_perfil._color_fondo = "surface"
    barra_perfil = ttk.Scrollbar(area_perfil, orient="vertical", command=scroll_perfil.yview)
    scroll_perfil.configure(yscrollcommand=barra_perfil.set)
    barra_perfil.pack(side="right", fill="y")
    scroll_perfil.pack(side="left", fill="both", expand=True)
    p = marco(scroll_perfil, "surface")
    ventana_perfil = scroll_perfil.create_window((0, 0), window=p, anchor="nw")
    p.bind("<Configure>", lambda e=None: scroll_perfil.configure(scrollregion=scroll_perfil.bbox("all")))
    scroll_perfil.bind("<Configure>", lambda e=None: scroll_perfil.itemconfigure(ventana_perfil, width=e.width) if e is not None else None)
    perfil._scroll_target = scroll_perfil
    win.perfil_scroll = scroll_perfil
    Icono(p, "user-round", "#2563EB", 40).pack(anchor="w", pady=(0, 10))
    nombre = Texto(p, "Tu profesional", 18, negrita=True, wraplength=235)
    nombre.pack(anchor="w")
    disponibilidad = Texto(p, "Toca una tarjeta para comparar.", 9, "muted", wraplength=235)
    disponibilidad.pack(anchor="w", pady=(8, 12))
    importe = Texto(p, "", 24, "accent", negrita=True)
    importe.pack(anchor="w")
    alcance = Texto(p, "", 9, "muted", wraplength=235)
    alcance.pack(anchor="w", pady=(4, 12))
    detalle = Texto(p, "", 10, "muted", wraplength=235)
    detalle.pack(anchor="w")
    valoracion = Texto(p, "", 9, "accent", wraplength=235)
    valoracion.pack(anchor="w", pady=12)
    Texto(p, "La tarifa es ilustrativa. Materiales y alcance se acuerdan antes de confirmar.",
          9, "muted", wraplength=235).pack(anchor="w", pady=(12, 0))
    def ajustar_perfil(event=None):
        for widget in p.winfo_children():
            if isinstance(widget, Texto):
                widget.configure(wraplength=max(100, p.winfo_width()-4))
    p.bind("<Configure>", ajustar_perfil, add="+")
    def desplazar_perfil(event=None):
        if event is not None and event.delta:
            scroll_perfil.yview_scroll(-1 if event.delta > 0 else 1, "units")
        return "break"
    for widget in (p, scroll_perfil, *p.winfo_children()):
        widget.bind("<MouseWheel>", desplazar_perfil)
    tabla = ListaTarjetas(cuerpo, al_seleccionar=lambda: mostrar_detalles(),
        vacio_titulo='No encontramos trabajadores con esa búsqueda.',
        vacio_texto='Prueba otro oficio o zona. También puedes quitar los filtros para volver a ver el catálogo.',
        accion_vacia=('Ver todos los oficios',lambda:restablecer()))
    tabla.pack(side="left", fill="both", expand=True)
    vincular_scroll(win, tabla)
    servicios = datos.obtener_servicios()
    por_nombre = {s["nombre"]: s for s in servicios}
    filtro.configure(values=["Todos los oficios"]+list(por_nombre))
    filtro.current(0)
    registros, calificaciones = {}, {}

    def obtener_seleccion():
        seleccion = tabla.selection()
        return registros.get(seleccion[0]) if seleccion else None

    def mostrar_detalles():
        t = obtener_seleccion()
        nombre.configure(text=t["nombre"] if t else "Tu profesional")
        disponibilidad.configure(text=("Disponible para recibir solicitudes" if t["disponible"] else "No disponible ahora") if t else "Toca una tarjeta para comparar.")
        importe.configure(text=dinero(t["estimado"]) if t else "")
        alcance.configure(text=(f"Estimación para {t['horas']:g} h · mínimo {t.get('minimo_horas',1):g} h" if t["modalidad"]=="hora" else "Precio de servicio de ejemplo") if t else "")
        detalle.configure(text=(t["servicio"]+" · "+t["zona"]+"\n\n"+t["descripcion"]) if t else "")
        valoracion.configure(text=perfiles.texto_valoracion(calificaciones.get(t["id"], {})) if t else "")
        favorito_btn.configure(text="Quitar favorito" if t and t["favorito"] else "Guardar favorito")
        for boton in (favorito_btn, perfil_btn):
            boton.state(["!disabled"] if t else ["disabled"])

    def construir_tarjeta(parent, t, clave):
        card = TarjetaSeleccionable(parent, padding=16, interactiva=True)
        body = card.cuerpo
        fila = marco(body, "surface")
        fila.pack(fill="x")
        Icono(fila, "wrench", "#2563EB" if t["disponible"] else "#536079", 40).pack(side="left", padx=(0, 12))
        texto = marco(fila, "surface")
        texto.pack(side="left", fill="x", expand=True)
        Texto(texto, t["nombre"], 14, negrita=True).pack(anchor="w")
        Texto(texto, t["servicio"]+" · "+t["zona"], 9, "muted", wraplength=340).pack(anchor="w", pady=(3, 0))
        precio = marco(fila, "surface")
        precio.pack(side="right", padx=(8, 0))
        tarifa = f"{dinero(t['tarifa_hora'])}/h" if t["modalidad"]=="hora" else dinero(t["precio_servicio"])
        Texto(precio, tarifa, 19, "accent", negrita=True).pack(anchor="e")
        Texto(precio, "por hora" if t["modalidad"]=="hora" else "por servicio", 8, "muted").pack(anchor="e")
        r = calificaciones.get(t["id"], {})
        puntuacion = perfiles.texto_valoracion(r)
        Texto(body, puntuacion+" · "+("Disponible" if t["disponible"] else "Sin disponibilidad"),
              9, "accent" if t["disponible"] else "muted", wraplength=580).pack(anchor="w", pady=(12, 5))
        visita = f" · visita {dinero(t['visita'])}" if t.get("visita") else ""
        minimo = f" · mínimo {t.get('minimo_horas',1):g} h" if t['modalidad']=='hora' else ''
        Texto(body, f"Estimado {dinero(t['estimado'])} MXN"+visita+minimo+" · materiales por confirmar",
              9, "muted", wraplength=580).pack(anchor="w")
        acciones = marco(body, "surface")
        acciones.pack(fill="x", pady=(10, 0))
        Texto(acciones, "PERFIL FICTICIO · SIN VERIFICAR", 7, "muted", negrita=True).pack(side="left")
        Boton(acciones, "Ver perfil", lambda: (tabla.selection_set(clave), ver_perfil())).pack(side="right")
        Boton(acciones, "Elegir", lambda: tabla.selection_set(clave), principal=True).pack(side="right", padx=8)
        return card

    def cargar_lista(event=None):
        from ..core import precios
        servicio = por_nombre.get(filtro.get())
        try:
            trabajadores = precios.obtener_ofertas(servicio["id"] if servicio else None,
                        busqueda=busqueda.get(), horas=horas.get(), modalidad=modalidad.get())
            trabajadores = [t for t in trabajadores if (not solo_disponibles.get() or t["disponible"])
                            and (not favoritos.get() or t["favorito"])]
            calificaciones.clear()
            calificaciones.update(perfiles.resumenes())
            if orden.get()=="Menor precio":
                trabajadores.sort(key=lambda t:(not t["disponible"], t["estimado"], t["nombre"]))
            elif orden.get()=="Opiniones locales":
                trabajadores.sort(key=lambda t:-calificaciones.get(t["id"], {}).get("local", {}).get("promedio", 0))
            elif orden.get()=="Disponibilidad":
                trabajadores.sort(key=lambda t:(not t["disponible"], t["nombre"]))
            else:
                trabajadores.sort(key=lambda t:t["nombre"])
        except ValueError as error:
            cantidad.configure(text=str(error))
            return False
        except (OSError, datos.sqlite3.Error) as error:
            aviso_error(win, error)
            return False
        registros.clear()
        registros.update({f"{t['id']}|{t['servicio_id']}":t for t in trabajadores})
        tabla.cargar(trabajadores, construir_tarjeta, clave=lambda t:f"{t['id']}|{t['servicio_id']}")
        cantidad.configure(text=f"{len(trabajadores)} profesionales · tarifas de ejemplo en MXN · llegada por acordar")
        mostrar_detalles()
        return True

    def seleccionar_trabajador():
        if not obtener_seleccion():
            messagebox.showwarning("Elige un trabajador", "Toca una tarjeta para elegir a tu profesional.", parent=win.winfo_toplevel())
            return
        mostrar_detalles()

    def ver_perfil():
        if not cargar_lista():
            return
        t = obtener_seleccion()
        if t:
            abrir_perfil(win, t["id"], t["servicio_id"], horas=t["horas"], modalidad=t["modalidad"])

    def solicitar_servicio():
        # Recalcula también cuando se escribió una duración sin salir del campo.
        if not cargar_lista():
            return
        t = obtener_seleccion()
        if not t:
            messagebox.showwarning("Elige un trabajador", "Toca una tarjeta para elegir a tu profesional.", parent=win.winfo_toplevel())
            return
        if not t["disponible"]:
            messagebox.showwarning("No disponible", "Este profesional no está disponible. Puedes elegir otro.", parent=win.winfo_toplevel())
            return
        servicio = next(s for s in servicios if s["id"]==t["servicio_id"])
        def mostrar_solicitud(identificador):
            raiz=win._root()
            if hasattr(raiz, "ver_solicitud"):
                raiz.ver_solicitud(identificador)
            else:
                from .win_table import open_win_table
                historial=open_win_table(raiz)
                historial.tabla.selection_set(identificador)
                historial.tabla.see(identificador)
        open_win_form(win, servicio=servicio.copy(), trabajador=t.copy(), on_submit=mostrar_solicitud)

    def cambiar_favorito():
        t=obtener_seleccion()
        if not t:
            return
        try:
            datos.alternar_favorito(t["id"])
        except (ValueError, OSError, datos.sqlite3.Error) as error:
            aviso_error(win, error)
            return
        cargar_lista()
        notificar_cambio(win)

    def seleccionar_categoria(valor):
        preferencia = getattr(win._root(), '_preferencia_busqueda', None) or {}
        if preferencia:
            horas.set(str(preferencia.get('horas', horas.get())))
            modalidad.set(preferencia.get('modalidad', modalidad.get()))
            win._root()._preferencia_busqueda = None
        for servicio in servicios:
            if valor in (servicio["id"], servicio["nombre"], servicio["id"].removeprefix("serv-")):
                filtro.set(servicio["nombre"])
                cargar_lista()
                return
        filtro.current(0)
        cargar_lista()

    def restablecer():
        filtro.current(0)
        solo_disponibles.set(False)
        favoritos.set(False)
        orden.set("Menor precio")
        busqueda.set("")
        cargar_lista()

    def buscar(texto):
        restablecer()
        busqueda.set(texto)
        cargar_lista()
        entrada.focus_set()

    def ver_favoritos():
        filtro.current(0)
        solo_disponibles.set(False)
        busqueda.set("")
        favoritos.set(True)
        cargar_lista()

    filtro.bind("<<ComboboxSelected>>", cargar_lista)
    orden.bind("<<ComboboxSelected>>", cargar_lista)
    from .carga import ActualizacionPendiente
    carga_busqueda = ActualizacionPendiente(win, cargar_lista)
    busqueda.trace_add("write", carga_busqueda.solicitar)
    entrada.bind('<Return>',lambda evento=None:carga_busqueda.ejecutar())
    entrada.bind('<Escape>',lambda evento=None:busqueda.set(''))
    win.bind("<<DatosActualizados>>", cargar_lista)
    win.tabla, win.actualizar, win.buscar = tabla, cargar_lista, buscar
    win.seleccionar_categoria, win.ver_favoritos = seleccionar_categoria, ver_favoritos
    win.modalidad_cobro, win.horas_estimadas = modalidad, horas
    seleccionar_categoria(categoria)
    return win


def abrir_perfil(parent, trabajador_id, servicio_id=None, horas=2, modalidad="hora"):
    from .win_home import abrir_reporte
    perfil = perfiles.obtener_perfil(trabajador_id)
    win = crear_ventana(parent, "Perfil del trabajador", 1080, 780)
    frame = marco(win)
    frame.pack(fill="both", expand=True, padx=24, pady=18)
    pie = marco(frame)
    pie.pack(side="bottom", fill="x", pady=(12, 0))
    def solicitar():
        from ..core import precios
        t = next((t for t in precios.obtener_ofertas(servicio_id, horas=horas, modalidad=modalidad)
                  if t["id"]==str(trabajador_id)), None)
        if not t or not t["disponible"]:
            messagebox.showwarning("No disponible", "Este profesional no está disponible. Elige otro.", parent=win.winfo_toplevel())
            return
        servicio = next(s for s in datos.obtener_servicios() if s["id"]==t["servicio_id"])
        open_win_form(win, servicio, t, on_submit=getattr(win._root(), "ver_solicitud", None))
    Boton(pie, "Solicitar servicio", solicitar, principal=True).pack(side="left")
    Boton(pie, "Reportar perfil", lambda: abrir_reporte(win, trabajador_id=str(trabajador_id))).pack(side="left", padx=8)
    Boton(pie, "Cerrar", lambda: cerrar_vista(win)).pack(side="right")
    contenido = ListaTarjetas(frame)
    contenido.pack(fill="both", expand=True)
    vincular_scroll(win, contenido)
    card = Superficie(contenido.contenido, padding=24)
    card.pack(fill="x", pady=(0, 16))
    body = card.cuerpo
    Icono(body, "user-round", "#2563EB", 64).pack(side="left", anchor="n", padx=(0, 20))
    textos = marco(body, "surface")
    textos.pack(side="left", fill="x", expand=True)
    Texto(textos, perfil["nombre"], 25, negrita=True).pack(anchor="w")
    Texto(textos, " · ".join(perfil["oficios"])+" · "+perfil["zona"], 11, "muted", wraplength=750).pack(anchor="w", pady=(5, 12))
    Texto(textos, perfiles.texto_valoracion(perfil["valoraciones"]), 12, "accent", negrita=True, wraplength=750).pack(anchor="w")
    for texto in (perfil["descripcion"], f"Experiencia declarada de ejemplo: {perfil['experiencia']} años.",
                  f"{perfil['trabajos_locales']} servicios finalizados en esta instalación.",
                  "Perfil ficticio. Identidad, licencias y seguros sin verificar."):
        Texto(textos, texto, 10, "muted", wraplength=750).pack(anchor="w", pady=6)
    Texto(contenido.contenido, "Opiniones", 18, negrita=True).pack(anchor="w", pady=(0, 12))
    for resena in perfil["resenas"]:
        opinion = Superficie(contenido.contenido, padding=18)
        opinion.pack(fill="x", pady=(0, 10))
        Texto(opinion.cuerpo, "★"*resena["estrellas"]+"☆"*(5-resena["estrellas"]), 17, "accent", negrita=True).pack(anchor="w")
        origen = "Opinión de ejemplo" if resena["ejemplo"] else "Solicitud local · sin identidad verificada"
        Texto(opinion.cuerpo, resena["alias"]+" · "+origen, 9, "muted").pack(anchor="w", pady=(4, 10))
        Texto(opinion.cuerpo, resena["comentario"], 11, wraplength=800).pack(anchor="w")
        Boton(opinion.cuerpo, "Reportar opinión", lambda r=resena: abrir_reporte(win, trabajador_id=str(trabajador_id), resena_id=r["id"])).pack(anchor="e", pady=(10, 0))
    if not perfil["resenas"]:
        Texto(contenido.contenido, "Este perfil todavía no tiene opiniones.", 11, "muted").pack(anchor="w")
    return win
