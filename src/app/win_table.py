"""Solicitudes y cotizaciones en tarjetas, con revisión antes de confirmar."""
import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter.scrolledtext import ScrolledText
from ..core import datos
from .diseno import Boton, Icono, Pasos, Superficie, Texto, fuente, marco, paleta
from .tarjetas import ListaTarjetas, TarjetaSeleccionable, vincular_scroll
from .ui import cerrar_vista, crear_ventana, aviso_error, notificar_cambio, dinero, fecha_corta


def open_win_table(parent):
    win = crear_ventana(parent, "Mis solicitudes", 1120, 780)
    frame = marco(win)
    frame.pack(fill="both", expand=True, padx=24, pady=18)
    Texto(frame, "Tus servicios", 25, negrita=True).pack(anchor="w")
    Texto(frame, "Todo lo que acordaste, en un solo lugar.", 11, "muted").pack(anchor="w", pady=(6, 16))
    filtros = marco(frame)
    filtros.pack(fill="x", pady=(0, 14))
    estado = ttk.Combobox(filtros, values=["Todos"]+list(datos.ESTADOS.values()), state="readonly", width=18)
    estado.current(0)
    estado.pack(side="left", padx=(0, 10))
    busqueda = tk.StringVar()
    entrada = ttk.Entry(filtros, textvariable=busqueda)
    entrada.pack(side="left", fill="x", expand=True)
    Boton(filtros, "Actualizar", lambda: actualizar()).pack(side="left", padx=(8, 0))
    pie = marco(frame)
    pie.pack(side="bottom", fill="x", pady=(12, 0))
    Boton(pie, "Ver detalles", lambda: ver_detalles(), principal=True).pack(side="left")
    Boton(pie, "Seguimiento", lambda: seguimiento()).pack(side="left", padx=8)
    Boton(pie, "Cancelar solicitud", lambda: cancelar_seleccion()).pack(side="left")
    Boton(pie, "Exportar CSV", lambda: exportar()).pack(side="right")
    Boton(pie, "Cerrar", lambda: cerrar_vista(win)).pack(side="right", padx=8)
    acciones = marco(frame)
    acciones.pack(fill="x", pady=(0, 12))
    Boton(acciones, "Valorar servicio", lambda: valorar_seleccion()).pack(side="left")
    Boton(acciones, "Ayuda de esta solicitud", lambda: reportar_seleccion()).pack(side="left", padx=8)
    mensaje = Texto(frame, "", 9, "muted")
    mensaje.pack(side="bottom", anchor="w", pady=(8, 0))
    def buscar_servicio():
        from .win_list import open_win_list
        open_win_list(win)
    tabla = ListaTarjetas(frame, vacio_titulo="Aquí verás tus servicios",
        vacio_texto="Pide ayuda para tu casa. Si ya hiciste una solicitud, cambia los filtros para encontrarla.",
        accion_vacia=("Buscar un servicio", buscar_servicio))
    tabla.pack(fill="both", expand=True)
    vincular_scroll(win, tabla)
    registros, visibles = {}, []

    def seleccion():
        filas = tabla.selection()
        if not filas:
            messagebox.showwarning("Selecciona una solicitud", "Toca una tarjeta de servicio para continuar.", parent=win.winfo_toplevel())
            return None
        return registros.get(filas[0])

    def construir_tarjeta(parent, s, clave):
        card = TarjetaSeleccionable(parent, padding=18, interactiva=True)
        b = card.cuerpo
        fila = marco(b, "surface")
        fila.pack(fill="x")
        Icono(fila, "check" if s["estado"]=="completada" else "wrench", "#087F72" if s["estado"]=="completada" else "#2563EB", 44).pack(side="left", padx=(0, 14))
        textos = marco(fila, "surface")
        textos.pack(side="left", fill="x", expand=True)
        Texto(textos, s["servicio"], 17, negrita=True).pack(anchor="w")
        Texto(textos, s["trabajador"]+" · #"+s["numero"], 10, "muted").pack(anchor="w", pady=(3, 0))
        lateral = marco(fila, "surface")
        lateral.pack(side="right")
        Texto(lateral, dinero(s["importe"])+" MXN" if s["importe"] is not None else "Por cotizar",
              19, "accent", negrita=True).pack(anchor="e")
        Texto(lateral, s["estado_texto"], 10, "success" if s["estado"]=="completada" else "muted").pack(anchor="e", pady=(3, 0))
        Texto(b, fecha_corta(s["fecha"])+" · "+s["horario"]+" · Prioridad "+s["urgencia"],
              9, "muted", wraplength=850).pack(anchor="w", pady=(12, 8))
        if s.get("estimacion") and s["importe"] is None:
            Texto(b, "Estimado inicial "+dinero(s["estimacion"]["estimado"])+" MXN · pendiente de cotización",
                  9, "muted", wraplength=850).pack(anchor="w", pady=(0, 8))
        botones = marco(b, "surface")
        botones.pack(fill="x")
        Boton(botones, "Abrir servicio", lambda: (tabla.selection_set(clave), ver_detalles()), principal=True).pack(side="right")
        Boton(botones, "Ver avance", lambda: (tabla.selection_set(clave), seguimiento())).pack(side="right", padx=8)
        return card

    def actualizar(event=None):
        try:
            solicitudes = datos.obtener_solicitudes()
        except (OSError, datos.sqlite3.Error) as error:
            aviso_error(win, error)
            return
        registros.clear()
        registros.update({s["id"]:s for s in solicitudes})
        visibles.clear()
        termino = datos.texto_busqueda(busqueda.get().strip())
        for s in solicitudes:
            if termino in datos.texto_busqueda(f"{s['numero']} {s['servicio']} {s['trabajador']} {s['cliente']}") and (estado.get()=="Todos" or estado.get()==s["estado_texto"]):
                fila = dict(s)
                fila["_values"] = (s["numero"], s["servicio"], s["trabajador"], fecha_corta(s["fecha"]), s["importe"], s["estado_texto"])
                visibles.append(fila)
        tabla.cargar(visibles, construir_tarjeta)
        mensaje.configure(text=f"{len(visibles)} servicios · Guardado automático" if visibles else "Tus solicitudes aparecerán aquí al pedir un servicio.")

    def seguimiento():
        s=seleccion()
        if s:
            from .win_canvas import open_win_canvas
            open_win_canvas(win, s["id"])

    def ver_detalles():
        s=seleccion()
        if s:
            abrir_detalles(win, s["id"], actualizar)

    def valorar_seleccion():
        s=seleccion()
        if s:
            abrir_valoracion(win, s["id"])

    def reportar_seleccion():
        s=seleccion()
        if s:
            from .win_home import abrir_reporte
            abrir_reporte(win, solicitud_id=s["id"])

    def cancelar_seleccion():
        s=seleccion()
        if not s:
            return
        if s["estado"] not in ("pendiente", "cotizada", "cotizacion_aceptada"):
            messagebox.showinfo("No se puede cancelar", "Solo puedes cancelar antes de iniciar el trabajo.", parent=win.winfo_toplevel())
            return
        if not messagebox.askyesno("Cancelar solicitud", f"¿Cancelar la solicitud #{s['numero']} de {s['servicio']}?", parent=win.winfo_toplevel()):
            return
        try:
            datos.cancelar_solicitud(s["id"])
        except (ValueError, OSError, datos.sqlite3.Error) as error:
            aviso_error(win, error)
            return
        actualizar()
        notificar_cambio(win)

    def exportar():
        if not visibles:
            messagebox.showinfo("Sin resultados", "No hay solicitudes visibles para exportar.", parent=win.winfo_toplevel())
            return
        ruta = filedialog.asksaveasfilename(parent=win.winfo_toplevel(), title="Exportar solicitudes",
                    defaultextension=".csv", initialfile="solicitudes_ofivanta.csv", filetypes=[("Archivo CSV", "*.csv")])
        if not ruta:
            return
        try:
            with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
                writer=csv.writer(archivo)
                writer.writerow(["Solicitud", "Servicio", "Trabajador", "Fecha", "Horario preferido", "Prioridad", "Importe acordado MXN", "Estado"])
                for s in visibles:
                    fila=[s["numero"], s["servicio"], s["trabajador"], s["fecha"], s["horario"], s["urgencia"],
                          str(s["importe"]) if s["importe"] is not None else "Por cotizar", s["estado_texto"]]
                    writer.writerow(["'"+str(v) if str(v).startswith(("=", "+", "-", "@")) else v for v in fila])
        except OSError as error:
            aviso_error(win, error)
            return
        messagebox.showinfo("Archivo guardado", "Las solicitudes visibles se exportaron correctamente.", parent=win.winfo_toplevel())

    estado.bind("<<ComboboxSelected>>", actualizar)
    from .carga import ActualizacionPendiente
    carga_busqueda = ActualizacionPendiente(win, actualizar)
    busqueda.trace_add("write", carga_busqueda.solicitar)
    win.bind("<<DatosActualizados>>", actualizar)
    win.actualizar, win.tabla = actualizar, tabla
    actualizar()
    return win


def abrir_detalles(parent, solicitud_id, on_change=None):
    win = crear_ventana(parent, "Detalle de solicitud", 1120, 800)
    frame = marco(win)
    frame.pack(fill="both", expand=True, padx=24, pady=18)
    Texto(frame, "Tu servicio", 25, negrita=True).pack(anchor="w")
    resumen = Texto(frame, "", 11, "muted")
    resumen.pack(anchor="w", pady=(6, 14))
    pie = marco(frame)
    pie.pack(side="bottom", fill="x", pady=(12, 0))
    aceptar_btn = Boton(pie, "Aceptar cotización", lambda: aceptar(), principal=True)
    aceptar_btn.pack(side="left")
    def seguimiento():
        from .win_canvas import open_win_canvas
        open_win_canvas(win, solicitud_id)
    Boton(pie, "Ver seguimiento", seguimiento).pack(side="left", padx=8)
    valorar_btn = Boton(pie, "Valorar", lambda: abrir_valoracion(win, solicitud_id))
    valorar_btn.pack(side="left")
    def reportar():
        from .win_home import abrir_reporte
        abrir_reporte(win, solicitud_id=solicitud_id)
    Boton(pie, "Reportar", reportar).pack(side="left", padx=8)
    Boton(pie, "Cerrar", lambda: cerrar_vista(win)).pack(side="right")
    cuerpo = marco(frame)
    cuerpo.pack(fill="both", expand=True)
    info_card = Superficie(cuerpo, padding=20, width=300)
    info_card.pack(side="right", fill="y", padx=(16, 0))
    info_card.pack_propagate(False)
    body = info_card.cuerpo
    Icono(body, "clipboard-list", "#2563EB", 48).pack(anchor="w", pady=(0, 12))
    profesional = Texto(body, "", 18, negrita=True, wraplength=255)
    profesional.pack(anchor="w")
    info = ScrolledText(body, height=10, width=1, wrap="word", font=fuente(body, 10),
        bg=paleta(body)["surface"], fg=paleta(body)["muted"], relief="flat", bd=0,
        highlightthickness=0, state="disabled", cursor="arrow")
    info.pack(fill="both", expand=True, pady=(12, 0))
    condiciones = Texto(body, "", 10, "accent", wraplength=255)
    condiciones.pack(anchor="w", pady=(16, 0))
    Texto(body, "No hay cargos ni pagos reales en esta demostración.", 9, "muted", wraplength=255).pack(side="bottom", anchor="w")
    izquierdo = marco(cuerpo)
    izquierdo.pack(side="left", fill="both", expand=True)
    Texto(izquierdo, "Propuestas para tu trabajo", 17, negrita=True).pack(anchor="w", pady=(0, 12))
    cot = ListaTarjetas(izquierdo, al_seleccionar=lambda: elegir(),
        vacio_titulo="Tu cotización está pendiente",
        vacio_texto="El profesional debe revisar el trabajo y acordar el alcance contigo antes de confirmar un precio.")
    cot.pack(fill="both", expand=True)
    vincular_scroll(win, cot)
    cotizaciones, solicitud = {}, {}

    def construir_cotizacion(parent, q, clave):
        card=TarjetaSeleccionable(parent, padding=20, interactiva=True)
        b=card.cuerpo
        fila=marco(b, "surface")
        fila.pack(fill="x")
        Texto(fila, dinero(q["importe"])+" MXN", 27, "accent", negrita=True).pack(side="left")
        Texto(fila, q["estado"].replace("_", " ").capitalize(), 10, "muted").pack(side="right")
        Texto(b, "Materiales incluidos" if q["materiales_incluidos"] else "Materiales por separado: revisa el alcance",
              11, negrita=True, wraplength=550).pack(anchor="w", pady=(12, 6))
        Texto(b, q["condiciones"], 11, "muted", wraplength=550).pack(anchor="w", pady=(0, 12))
        d=q["desglose"]
        materiales=q.get("materiales", 0)
        mano_obra=q.get("mano_obra")
        if mano_obra is None:
            mano_obra=q["importe"]-materiales
        Texto(b, f"Mano de obra {dinero(mano_obra)} · materiales {dinero(materiales)}",
              10, "muted", wraplength=550).pack(anchor="w", pady=(0, 8))
        Texto(b, f"Reparto de ejemplo: comisión {d['porcentaje']} % · Ofivanta {dinero(d['comision'])} · profesional {dinero(d['neto'])}",
              9, "muted", wraplength=550).pack(anchor="w", pady=(0, 12))
        def ajustar_textos(event=None):
            for widget in b.winfo_children():
                if isinstance(widget, Texto):
                    widget.configure(wraplength=max(100, b.winfo_width()-16))
        b.bind("<Configure>", ajustar_textos, add="+")
        Boton(b, "Elegir cotización", lambda: cot.selection_set(clave), principal=True).pack(anchor="e")
        return card

    def cargar(event=None):
        try:
            s=datos.obtener_solicitud(solicitud_id)
        except (OSError, datos.sqlite3.Error) as error:
            aviso_error(win, error)
            return
        if not s:
            cerrar_vista(win)
            return
        solicitud.clear()
        solicitud.update(s)
        resumen.configure(text=f"#{s['numero']} · {s['servicio']} · {s['estado_texto']}")
        profesional.configure(text=s["trabajador"])
        info.configure(state="normal")
        info.delete("1.0", "end")
        info.insert("1.0", f"{s['servicio']} · {s['zona']}\n\n{s['cliente']}\n{s['contacto']}\n\n"
                f"{s['domicilio']}\n\n{fecha_corta(s['fecha'])} · {s['horario']}\n\n{s['descripcion']}")
        if s.get("estimacion"):
            e=s["estimacion"]
            modo=f"Por hora · {e['horas']:g} h estimadas" if e['modalidad']=='hora' else "Por servicio"
            info.insert("end", f"\n\nEstimado inicial: {dinero(e['estimado'])} MXN\n{modo}\nMateriales por confirmar. El precio se acuerda en la cotización.")
        info.configure(state="disabled")
        cotizaciones.clear()
        cotizaciones.update({q["id"]:q for q in s["cotizaciones"]})
        cot.cargar(list(cotizaciones.values()), construir_cotizacion)
        if cotizaciones:
            elegida=next((q["id"] for q in s["cotizaciones"] if q["estado"]=="aceptada"), s["cotizaciones"][0]["id"])
            cot.selection_set(elegida)
        else:
            condiciones.configure(text="Todavía no hay una cotización. Puedes crear una desde la demostración de seguimiento.")
            aceptar_btn.state(["disabled"])
        valorar_btn.state(["!disabled"] if s["estado"]=="completada" else ["disabled"])

    def elegir():
        filas=cot.selection()
        q=cotizaciones.get(filas[0]) if filas else None
        if not q:
            aceptar_btn.state(["disabled"])
            return
        condiciones.configure(text="Revisa el precio, los materiales y el alcance. La comisión de la plataforma ya está contemplada; no se agrega un cobro oculto al cliente.")
        aceptar_btn.state(["!disabled"] if q["estado"]=="pendiente" and solicitud.get("estado")=="cotizada" else ["disabled"])

    def aceptar():
        filas=cot.selection()
        q=cotizaciones.get(filas[0]) if filas else None
        if not q:
            return
        mensaje=(f"¿Aceptar la cotización por {dinero(q['importe'])} MXN?\n"
                 f"Materiales: {'incluidos' if q['materiales_incluidos'] else 'por separado'}\n\n{q['condiciones']}\n\n"
                 "Esto confirma la solicitud en el prototipo. No se realiza ningún pago.")
        if not messagebox.askyesno("Aceptar cotización", mensaje, parent=win.winfo_toplevel()):
            return
        try:
            datos.aceptar_cotizacion(q["id"])
        except (ValueError, OSError, datos.sqlite3.Error) as error:
            aviso_error(win, error)
            return
        cargar()
        notificar_cambio(win)
        if on_change:
            on_change()

    win.bind("<<DatosActualizados>>", cargar)
    win.cotizaciones, win.actualizar = cot, cargar
    cargar()
    return win


def abrir_valoracion(parent, solicitud_id):
    from ..core import perfiles
    solicitud = datos.obtener_solicitud(solicitud_id)
    if not solicitud or solicitud["estado"]!="completada":
        messagebox.showinfo("Primero finaliza el servicio", "Puedes valorar una solicitud cuando esté finalizada.", parent=parent.winfo_toplevel())
        return None
    perfil = perfiles.obtener_perfil(solicitud["trabajador_id"])
    if any(r["solicitud_id"]==solicitud_id for r in perfil["resenas"]):
        messagebox.showinfo("Ya registraste una opinión", "Cada solicitud finalizada admite una opinión.", parent=parent.winfo_toplevel())
        return None
    win=crear_ventana(parent, "Valorar servicio", 960, 720)
    frame=marco(win)
    frame.pack(fill="both", expand=True, padx=24, pady=24)
    card=Superficie(frame, padding=24)
    card.pack(fill="both", expand=True)
    b=card.cuerpo
    Icono(b, "star", "#2563EB", 48).pack(anchor="w", pady=(0, 14))
    Texto(b, "¿Cómo fue tu experiencia?", 24, negrita=True).pack(anchor="w")
    Texto(b, solicitud["servicio"]+" con "+solicitud["trabajador"]+" · #"+solicitud["numero"],
          11, "muted", wraplength=850).pack(anchor="w", pady=(6, 16))
    Texto(b, "Una opinión por solicitud local. No acredita identidad ni una compra verificada.",
          9, "muted", wraplength=850).pack(anchor="w", pady=(0, 12))
    estrellas=tk.IntVar(value=0)
    opciones=marco(b, "surface")
    opciones.pack(fill="x", pady=(0, 16))
    for n in range(1, 6):
        ttk.Radiobutton(opciones, text=str(n)+" ★", value=n, variable=estrellas).pack(side="left", padx=(0, 22))
    Texto(b, "Cuenta qué salió bien o qué podría mejorar. No publiques datos personales.", 10, "muted", wraplength=850).pack(anchor="w")
    comentario=ScrolledText(b, height=5, font=fuente(b, 11), wrap="word")
    comentario.pack(fill="both", expand=True, pady=12)
    pie=marco(b, "surface")
    pie.pack(fill="x")
    def guardar():
        try:
            perfiles.validar_opinion(comentario.get("1.0", "end").strip())
            if not 1<=estrellas.get()<=5:
                raise ValueError("Elige de 1 a 5 estrellas.")
        except ValueError as error:
            aviso_error(win, error)
            return
        if not messagebox.askyesno("Publicar opinión local", "¿Guardar esta opinión en el perfil de ejemplo? Podrán leerla las personas con acceso a esta instalación.", parent=win.winfo_toplevel()):
            return
        try:
            perfiles.guardar_resena(solicitud_id, estrellas.get(), comentario.get("1.0", "end").strip())
        except (ValueError, OSError, datos.sqlite3.Error) as error:
            aviso_error(win, error)
            return
        notificar_cambio(win)
        cerrar_vista(win)
    Boton(pie, "Guardar opinión", guardar, principal=True).pack(side="left")
    Boton(pie, "Cancelar", lambda: cerrar_vista(win)).pack(side="right")
    win.estrellas, win.comentario = estrellas, comentario
    return win
