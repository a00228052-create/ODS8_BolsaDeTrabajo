"""Solicitud guiada con presupuesto de ejemplo y revisión antes de enviar."""
from datetime import date, timedelta
import tkinter as tk
from tkinter import ttk, messagebox
from ..core.datos import guardar_solicitud as _guardar_solicitud
from ..core import datos
from .diseno import Boton, Icono, Pasos, Superficie, Texto, fuente, marco, paleta
from .ui import cerrar_vista, crear_ventana, aviso_error, notificar_cambio
from .tarjetas import ListaTarjetas, vincular_scroll


class VentanaSolicitud:
    def __init__(self, parent, servicio=None, trabajador=None, guardar_callback=None, on_close=None, on_submit=None):
        self.servicio, self.trabajador = servicio, trabajador
        self.guardar_callback = guardar_callback if guardar_callback is not None else _guardar_solicitud
        self.on_close, self.on_submit = on_close, on_submit
        self.guardando = False
        self.ventana = crear_ventana(parent, "Solicitar servicio", 1120, 800)
        self.ventana.formulario = self
        if isinstance(self.ventana, tk.Toplevel):
            self.ventana.transient(parent.winfo_toplevel())
            self.ventana.protocol("WM_DELETE_WINDOW", self.cerrar)
        frame = marco(self.ventana)
        frame.pack(fill="both", expand=True, padx=24, pady=18)
        Texto(frame, "Prepara tu servicio", 25, negrita=True).pack(anchor="w")
        Texto(frame, "Explica lo que necesitas. Revisa la propuesta antes de confirmar.",
              10, "muted").pack(anchor="w", pady=(6, 14))
        pie = marco(frame)
        pie.pack(side="bottom", fill="x", pady=(12, 0))
        Boton(pie, "Cancelar", self.cerrar).pack(side="left")
        self.enviar_btn = Boton(pie, "Revisar y enviar solicitud", self.validar_y_confirmar, principal=True)
        self.enviar_btn.pack(side="right")
        cuerpo = marco(frame)
        cuerpo.pack(fill="both", expand=True)
        resumen = Superficie(cuerpo, padding=20, width=310)
        resumen.pack(side="right", fill="y", padx=(16, 0))
        resumen.pack_propagate(False)
        scroll_resumen = tk.Canvas(resumen.cuerpo, bg=paleta(resumen)["surface"], highlightthickness=0, width=260)
        scroll_resumen._color_fondo = "surface"
        barra_resumen = ttk.Scrollbar(resumen.cuerpo, orient="vertical", command=scroll_resumen.yview)
        scroll_resumen.configure(yscrollcommand=barra_resumen.set)
        barra_resumen.pack(side="right", fill="y")
        scroll_resumen.pack(side="left", fill="both", expand=True)
        body = marco(scroll_resumen, "surface")
        ventana_resumen = scroll_resumen.create_window((0, 0), window=body, anchor="nw")
        body.bind("<Configure>", lambda e=None: scroll_resumen.configure(scrollregion=scroll_resumen.bbox("all")))
        scroll_resumen.bind("<Configure>", lambda e=None: scroll_resumen.itemconfigure(ventana_resumen, width=e.width) if e is not None else None)
        resumen._scroll_target = scroll_resumen
        self.resumen_canvas = scroll_resumen
        Icono(body, "wrench", "#2563EB", 48).pack(anchor="w", pady=(0, 12))
        self.lbl_servicio = Texto(body, self.texto_seleccion(servicio), 20, negrita=True, wraplength=265)
        self.lbl_servicio.pack(anchor="w")
        self.lbl_trabajador = Texto(body, self.texto_seleccion(trabajador), 12, "muted", wraplength=265)
        self.lbl_trabajador.pack(anchor="w", pady=(6, 14))
        self.precio = Texto(body, "Por cotizar", 26, "accent", negrita=True)
        self.precio.pack(anchor="w")
        self.precio_detalle = Texto(body, "", 10, "muted", wraplength=265)
        self.precio_detalle.pack(anchor="w", pady=(6, 16))
        Texto(body, "Materiales por confirmar", 10, negrita=True).pack(anchor="w")
        Texto(body, "El importe es ilustrativo y no se cobra al enviar. El profesional confirma el alcance y emite su cotización.",
              10, "muted", wraplength=265).pack(anchor="w", pady=(8, 18))
        Pasos(body, ["Describe", "Acuerda", "Confirma"]).pack(fill="x")
        Texto(body, "Perfiles ficticios. Sin garantía, seguros o identidad verificados.", 9, "muted", wraplength=265).pack(anchor="w", pady=(12, 0))
        if not servicio or not trabajador:
            def elegir():
                raiz=self.ventana._root()
                self.cerrar()
                from .win_list import open_win_list
                open_win_list(raiz)
            Boton(body, "Elegir en el catálogo", elegir, principal=True).pack(anchor="w")
        def ajustar_resumen(event=None):
            for widget in body.winfo_children():
                if isinstance(widget, Texto):
                    widget.configure(wraplength=max(100, body.winfo_width()-4))
        body.bind("<Configure>", ajustar_resumen, add="+")
        def desplazar_resumen(event=None):
            if event is not None and event.delta:
                scroll_resumen.yview_scroll(-1 if event.delta > 0 else 1, "units")
            return "break"
        for widget in (body, scroll_resumen, *body.winfo_children()):
            widget.bind("<MouseWheel>", desplazar_resumen)

        area = ListaTarjetas(cuerpo)
        area.pack(side="left", fill="both", expand=True)
        self.canvas = area.canvas
        vincular_scroll(self.ventana, area)
        contenido = area.contenido
        self.nombre, self.contacto, self.domicilio = tk.StringVar(), tk.StringVar(), tk.StringVar()
        self.fecha = tk.StringVar(value=date.today().isoformat())
        self.horario, self.urgencia = tk.StringVar(value="Por acordar"), tk.StringVar(value="Normal")
        self.modalidad_cobro = tk.StringVar(value=trabajador.get("modalidad", "hora") if isinstance(trabajador, dict) else "hora")
        self.horas_estimadas = tk.StringVar(value=str(trabajador.get("horas", 2)) if isinstance(trabajador, dict) else "2")
        usuario = getattr(self.ventana._root(), "usuario", None)
        if usuario:
            self.nombre.set(usuario["nombre"])
            self.contacto.set(usuario.get("telefono") or usuario.get("correo", ""))
            self.domicilio.set(usuario.get("domicilio", ""))

        contacto = Superficie(contenido, padding=18)
        contacto.pack(fill="x", pady=(0, 12))
        campos = contacto.cuerpo
        Texto(campos, "01  ¿Dónde y para quién?", 15, negrita=True).pack(anchor="w", pady=(0, 8))
        # Este orden mantiene el recorrido del teclado y las integraciones del formulario.
        self._campo(campos, "Nombre completo", self.nombre)
        self._campo(campos, "Teléfono o correo de contacto", self.contacto)
        self._campo(campos, "Dirección del servicio", self.domicilio)
        fila = marco(campos, "surface")
        fila.pack(fill="x", pady=(10, 0))
        columna = marco(fila, "surface")
        columna.pack(side="left", fill="x", expand=True, padx=(0, 12))
        self._campo(columna, "Fecha (AAAA-MM-DD)", self.fecha)
        fechas = marco(fila, "surface")
        fechas.pack(side="right", anchor="s")
        Boton(fechas, "Hoy", lambda: self.fecha.set(date.today().isoformat())).pack(side="left")
        Boton(fechas, "Mañana", lambda: self.fecha.set((date.today()+timedelta(days=1)).isoformat())).pack(side="left", padx=(8, 0))
        preferencias = marco(campos, "surface")
        preferencias.pack(fill="x", pady=(12, 0))
        preferencias.columnconfigure(0, weight=1)
        preferencias.columnconfigure(1, weight=1)
        Texto(preferencias, "Horario preferido", 9, negrita=True).grid(row=0, column=0, sticky="w")
        Texto(preferencias, "Prioridad", 9, negrita=True).grid(row=0, column=1, sticky="w")
        ttk.Combobox(preferencias, textvariable=self.horario, values=datos.HORARIOS, state="readonly", width=1).grid(row=1, column=0, sticky="ew", padx=(0, 10), pady=(5, 0))
        ttk.Combobox(preferencias, textvariable=self.urgencia, values=datos.URGENCIAS, state="readonly", width=1).grid(row=1, column=1, sticky="ew", pady=(5, 0))

        trabajo = Superficie(contenido, padding=18)
        trabajo.pack(fill="x", pady=(0, 12))
        b = trabajo.cuerpo
        Texto(b, "02  Cuéntanos el trabajo", 15, negrita=True).pack(anchor="w", pady=(0, 10))
        self.descripcion = tk.Text(b, height=4, wrap="word", font=fuente(b, 11), relief="flat", bd=0,
                                   padx=12, pady=12, bg=paleta(b)["raised"], fg=paleta(b)["text"], insertbackground=paleta(b)["accent"])
        self.descripcion.pack(fill="x")
        self.contador = Texto(b, "0 / 3000 caracteres", 9, "muted")
        self.contador.pack(anchor="e", pady=4)
        self.descripcion.bind("<<Modified>>", self.actualizar_contador)
        Boton(b, "Usar descripción de ejemplo", self.usar_ejemplo).pack(anchor="w", pady=(4, 12))
        opcion = marco(b, "surface")
        opcion.pack(fill="x")
        ttk.Radiobutton(opcion, text="Por hora", variable=self.modalidad_cobro, value="hora", command=self.actualizar_precio).pack(side="left", padx=(0, 16))
        ttk.Radiobutton(opcion, text="Por servicio", variable=self.modalidad_cobro, value="servicio", command=self.actualizar_precio).pack(side="left")
        Texto(opcion, "Horas estimadas", 9, "muted").pack(side="left", padx=(16, 6))
        duracion = ttk.Spinbox(opcion, textvariable=self.horas_estimadas, from_=.5, to=12, increment=.5, width=5, command=self.actualizar_precio)
        duracion.pack(side="left")
        duracion.bind("<Return>", lambda e: self.actualizar_precio())
        duracion.bind("<FocusOut>", lambda e: self.actualizar_precio())

        legal = Superficie(contenido, padding=18)
        legal.pack(fill="x")
        b = legal.cuerpo
        Texto(b, "03  Revisa y decide", 15, negrita=True).pack(anchor="w", pady=(0, 10))
        Texto(b, "La fecha y el horario son preferencias. Deben acordarse con el profesional antes de comenzar.",
              10, "muted", wraplength=600).pack(anchor="w", pady=(0, 10))
        self.acepta_politicas, self.mayor_edad = tk.BooleanVar(value=False), tk.BooleanVar(value=False)
        ttk.Checkbutton(b, text="Leí las condiciones y el aviso de privacidad de esta versión.", variable=self.acepta_politicas).pack(anchor="w", pady=6)
        ttk.Checkbutton(b, text="Soy mayor de edad y tengo autorización para solicitar este servicio.", variable=self.mayor_edad).pack(anchor="w", pady=6)
        legales = marco(b, "surface")
        legales.pack(fill="x", pady=(8, 0))
        from .win_home import abrir_centro_ayuda
        Boton(legales, "Leer condiciones", lambda: abrir_centro_ayuda(self.ventana, "condiciones")).pack(side="left")
        Boton(legales, "Aviso de privacidad", lambda: abrir_centro_ayuda(self.ventana, "privacidad")).pack(side="left", padx=8)
        def ajustar_legal(event=None):
            for widget in legal.cuerpo.winfo_children():
                if isinstance(widget, Texto):
                    widget.configure(wraplength=max(100, legal.cuerpo.winfo_width()-4))
        legal.cuerpo.bind("<Configure>", ajustar_legal, add="+")
        Texto(contenido, "Ante una emergencia o peligro inmediato, llama al 911. Ofivanta no avisa a emergencias.",
              9, "muted", wraplength=600).pack(anchor="w", pady=12)
        preferencia = getattr(self.ventana._root(), "_solicitud_rapida", None)
        if preferencia and isinstance(servicio, dict) and preferencia["servicio_id"] == servicio.get("id"):
            self.domicilio.set(preferencia["domicilio"])
            self.fecha.set(preferencia["fecha"])
            self.horario.set(preferencia["horario"])
            self.urgencia.set(preferencia["urgencia"])
            if "horas_estimadas" in preferencia:
                self.horas_estimadas.set(str(preferencia["horas_estimadas"]))
            if "modalidad_cobro" in preferencia:
                self.modalidad_cobro.set(preferencia["modalidad_cobro"])
            self.ventana._root()._solicitud_rapida = None
        self.actualizar_precio()
        self.ventana.bind("<Control-Return>", lambda e: self.validar_y_confirmar())

    @staticmethod
    def texto_seleccion(valor):
        return str(valor.get("nombre", "Sin selección")) if isinstance(valor, dict) else str(valor or "Sin selección")

    def _campo(self, parent, texto, variable):
        Texto(parent, texto, 9, negrita=True).pack(anchor="w", pady=(8, 4))
        entrada = ttk.Entry(parent, textvariable=variable)
        entrada.pack(fill="x")
        if variable is self.nombre:
            entrada.focus_set()

    def actualizar_precio(self):
        if not isinstance(self.trabajador, dict) or not isinstance(self.servicio, dict):
            return
        from ..core import precios
        try:
            ofertas = precios.obtener_ofertas(self.servicio["id"], horas=self.horas_estimadas.get(), modalidad=self.modalidad_cobro.get())
            oferta = next(t for t in ofertas if t["id"] == self.trabajador["id"])
        except (ValueError, StopIteration):
            self.precio.configure(text="Revisa la duración")
            self.precio_detalle.configure(text="Indica una duración válida para comparar el presupuesto.")
            return False
        except (OSError, datos.sqlite3.Error) as error:
            self.precio.configure(text="Estimado no disponible")
            self.precio_detalle.configure(text="Intenta de nuevo antes de enviar tu solicitud.")
            aviso_error(self.ventana, error)
            return False
        self.precio.configure(text=f"${oferta['estimado']:,.2f}")
        modo = f"${oferta['tarifa_hora']:,.2f}/h × {oferta.get('horas_cobradas',oferta['horas']):g} h" if oferta["modalidad"]=="hora" else "Precio por servicio de ejemplo"
        minimo = f"\nMínimo {oferta.get('minimo_horas',1):g} h; estimaste {oferta['horas']:g} h." if oferta['modalidad']=='hora' and oferta['horas']<oferta.get('minimo_horas',1) else ''
        self.precio_detalle.configure(text=modo+minimo+"\nVisita incluida en la estimación.\nMateriales por acordar.")
        return True

    def actualizar_contador(self, event=None):
        if self.descripcion.edit_modified():
            cantidad = len(self.descripcion.get("1.0", "end-1c"))
            self.contador.configure(text=f"{cantidad} / 3000 caracteres")
            self.descripcion.edit_modified(False)

    def usar_ejemplo(self):
        ejemplos = {"serv-plomeria":"Hay una fuga debajo del lavabo. Necesito revisar la conexión y reparar la fuga.",
                    "serv-electricidad":"Un contacto de la sala dejó de funcionar. Necesito revisar la instalación.",
                    "serv-limpieza":"Necesito limpieza general de una casa de dos habitaciones. Quisiera acordar qué materiales incluye.",
                    "serv-pintura":"Quiero pintar las paredes de una habitación. Necesito una cotización de mano de obra y materiales."}
        if self.descripcion.get("1.0", "end").strip() and not messagebox.askyesno("Cambiar descripción",
                "¿Reemplazar tu descripción por un ejemplo editable?", parent=self.ventana.winfo_toplevel()):
            return
        self.descripcion.delete("1.0", "end")
        self.descripcion.insert("1.0", ejemplos.get(self.servicio.get("id") if isinstance(self.servicio, dict) else "",
             "Necesito ayuda con un trabajo en casa. Quisiera acordar una revisión, el alcance y el costo."))

    def _validar(self):
        if not isinstance(self.servicio, dict) or not isinstance(self.trabajador, dict):
            messagebox.showwarning("Elige un servicio", "Selecciona el oficio y el trabajador desde el catálogo.", parent=self.ventana.winfo_toplevel())
            return None
        campos = {"cliente":self.nombre.get().strip(), "contacto":self.contacto.get().strip(),
                  "domicilio":self.domicilio.get().strip(), "descripcion":self.descripcion.get("1.0", "end").strip(),
                  "fecha_deseada":self.fecha.get().strip(), "servicio":self.servicio.copy(), "trabajador":self.trabajador.copy(),
                  "estado":"Pendiente", "horario":self.horario.get(), "urgencia":self.urgencia.get(),
                  "modalidad_cobro":self.modalidad_cobro.get(), "horas_estimadas":self.horas_estimadas.get()}
        try:
            datos.validar_campos(campos["cliente"], campos["contacto"], campos["domicilio"], campos["descripcion"], campos["fecha_deseada"])
            from ..core import precios
            precios.estimar_trabajador(self.trabajador["id"], self.servicio["id"],
                                      horas=self.horas_estimadas.get(), modalidad=self.modalidad_cobro.get())
        except (ValueError, OSError, datos.sqlite3.Error) as error:
            aviso_error(self.ventana, error)
            return None
        if not self.acepta_politicas.get() or not self.mayor_edad.get():
            aviso_error(self.ventana, ValueError("Lee las condiciones y el aviso, y confirma que una persona mayor de edad autoriza el servicio."))
            self.canvas.yview_moveto(1)
            return None
        campos["acepta_politicas"] = True
        return campos

    def validar_y_confirmar(self):
        if self.guardando:
            return
        campos = self._validar()
        if campos is None:
            return
        if not self.actualizar_precio():
            return
        resumen = (f"Servicio: {self.texto_seleccion(self.servicio)}\nProfesional: {self.texto_seleccion(self.trabajador)}\n"
            f"Cliente: {campos['cliente']}\nContacto: {campos['contacto']}\nDirección: {campos['domicilio']}\n"
            f"Fecha: {campos['fecha_deseada']} · {campos['horario']}\n\n{campos['descripcion']}\n\n"
            f"Estimado de ejemplo: {self.precio.cget('text')} MXN; materiales por acordar.\n"
            "La solicitud queda pendiente de una cotización. No se realiza ningún pago.\n\n¿Enviar solicitud?")
        if messagebox.askyesno("Revisar solicitud", resumen, parent=self.ventana.winfo_toplevel()):
            self._guardar(campos)

    def _guardar(self, campos):
        self.guardando = True
        self.enviar_btn.state(["disabled"])
        try:
            resultado = self.guardar_callback(campos)
            identificador = resultado.get("id") if isinstance(resultado, dict) else resultado
            if not identificador:
                raise ValueError("No se recibió una confirmación de guardado. Revisa la integración del formulario.")
        except (ValueError, OSError, datos.sqlite3.Error, TypeError) as error:
            self.guardando = False
            self.enviar_btn.state(["!disabled"])
            aviso_error(self.ventana, error)
            return
        notificar_cambio(self.ventana)
        messagebox.showinfo("Solicitud registrada", f"Tu solicitud #{str(identificador)[:8].upper()} quedó pendiente de cotización.",
                            parent=self.ventana.winfo_toplevel())
        self.cerrar()
        if self.on_submit:
            self.on_submit(str(identificador))

    def cerrar(self):
        cerrar_vista(self.ventana)
        if self.on_close:
            self.on_close()


def open_win_form(parent, servicio=None, trabajador=None, guardar_callback=None, on_close=None, on_submit=None):
    raiz = parent._root()
    if hasattr(raiz, "navegador"):
        anterior = raiz.navegador.paginas.get("Solicitar servicio")
        if anterior is not None and hasattr(anterior, "formulario"):
            formulario = anterior.formulario
            misma_seleccion = (isinstance(servicio, dict) and isinstance(trabajador, dict)
                and isinstance(formulario.servicio, dict) and isinstance(formulario.trabajador, dict)
                and formulario.servicio.get("id")==servicio.get("id")
                and formulario.trabajador.get("id")==trabajador.get("id"))
            if misma_seleccion or servicio is None:
                raiz.navegador.mostrar(anterior)
                return formulario
            tiene_datos = any(v.get().strip() for v in (formulario.nombre, formulario.contacto, formulario.domicilio)) or formulario.descripcion.get("1.0", "end").strip()
            if tiene_datos and not messagebox.askyesno("Cambiar trabajador", "Hay una solicitud sin enviar. ¿Descartarla para elegir otro trabajador?", parent=raiz):
                raiz.navegador.mostrar(anterior)
                return formulario
    return VentanaSolicitud(parent, servicio, trabajador, guardar_callback, on_close, on_submit)
