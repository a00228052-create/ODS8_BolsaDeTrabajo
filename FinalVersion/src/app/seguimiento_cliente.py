"""Un solo espacio para el mapa, el estado y la cotización del servicio."""
import tkinter as tk
from tkinter import ttk, messagebox
from ..core import datos, avance
from .diseno import Boton, Icono, Superficie, Texto, fuente, marco, paleta
from .ui import crear_ventana, area_desplazable, aviso_error, notificar_cambio, dinero, fecha_legible


def construir_seguimiento(parent, solicitud_id=None):
    from .win_canvas import MapaServicio
    win = crear_ventana(parent, 'Seguimiento', 1180, 800)
    win.columnconfigure(0, minsize=360)
    win.columnconfigure(1, weight=1)
    win.rowconfigure(0, weight=1)
    panel = ttk.Frame(win, padding=(12, 8))
    panel.grid(row=0, column=0, sticky='nsew')
    body, scroll = area_desplazable(panel)
    panel._scroll_target = scroll
    win.scroll_canvas = scroll
    Texto(body, 'TU SERVICIO', 9, 'accent', negrita=True).pack(anchor='w')
    Texto(body, 'Todo en un lugar.', 22, negrita=True).pack(anchor='w', pady=(6, 16))
    combo = ttk.Combobox(body, state='readonly', width=30)
    combo.pack(fill='x', pady=(0, 12))
    ficha = Superficie(body, padding=16)
    ficha.pack(fill='x')
    titulo = Texto(ficha.cuerpo, '', 15, negrita=True, wraplength=285)
    titulo.pack(anchor='w')
    persona = Texto(ficha.cuerpo, '', 10, 'muted', wraplength=285)
    persona.pack(anchor='w', pady=(6, 10))
    estado = Texto(ficha.cuerpo, '', 11, 'accent', negrita=True, wraplength=285)
    estado.pack(anchor='w')
    detalle = Texto(ficha.cuerpo, '', 9, 'muted', wraplength=285)
    detalle.pack(anchor='w', pady=(8, 0))
    canvas = tk.Canvas(body, height=270, width=310, highlightthickness=0, bg=paleta(win)['bg'])
    canvas._color_fondo = 'bg'
    canvas.pack(fill='x', pady=12)
    ver = Boton(body, 'Ver solicitud y cotización', lambda: ver_solicitud(), principal=True)
    ver.pack(fill='x')
    notas = Texto(body, '', 9, 'muted', wraplength=295)
    notas.pack(anchor='w', pady=(10, 12))
    demo = Superficie(body, padding=14)
    demo.pack(fill='x', pady=(0, 12))
    simulacion = tk.BooleanVar(value=False)
    ttk.Checkbutton(demo.cuerpo, text='Probar como prestador de ejemplo', variable=simulacion,
                    command=lambda: dibujar()).pack(anchor='w')
    Texto(demo.cuerpo, 'Estos controles simulan al prestador. No envían avisos ni confirman pagos.',
          8, 'muted', wraplength=275).pack(anchor='w', pady=(8, 10))
    cotizar_btn = Boton(demo.cuerpo, 'Crear cotización', lambda: cotizar())
    cotizar_btn.pack(fill='x', pady=(0, 6))
    avanzar_btn = Boton(demo.cuerpo, 'Avanzar demostración', lambda: avanzar_demo())
    avanzar_btn.pack(fill='x', pady=(0, 6))
    iniciar_btn = Boton(demo.cuerpo, 'Iniciar servicio', lambda: cambiar('en_proceso'))
    iniciar_btn.pack(fill='x', pady=(0, 6))
    finalizar_btn = Boton(demo.cuerpo, 'Finalizar servicio', lambda: cambiar('completada'))
    finalizar_btn.pack(fill='x')
    derecha = ttk.Frame(win, padding=(0, 8, 12, 8))
    derecha.grid(row=0, column=1, sticky='nsew')
    actual, solicitudes = {}, {}
    seleccion = [solicitud_id]
    mapa = MapaServicio(derecha, lambda: dict(actual), lambda: combo.focus_set())

    def ver_solicitud():
        if not actual:
            messagebox.showinfo('Tu servicio', 'Elige un profesional y crea tu primera solicitud.', parent=win.winfo_toplevel())
            return
        from .win_table import abrir_detalles
        return abrir_detalles(win, actual['id'])

    def dibujar(event=None):
        p = paleta(win)
        canvas.configure(bg=p['bg'])
        canvas.delete('all')
        etapa = avance.obtener(actual['id'])['etapa'] if actual else 'vacia'
        pasos = [('pendiente', 'Solicitud enviada'), ('cotizada', 'Revisa tu cotización'),
                 ('confirmado', 'Servicio confirmado'), ('en_camino', 'En camino'),
                 ('llego', 'Llegó al domicilio'), ('en_trabajo', 'Trabajo en curso'), ('finalizado', 'Finalizado')]
        nombres = [s[0] for s in pasos]
        indice = nombres.index(etapa) if etapa in nombres else -1
        if not actual:
            canvas.create_text(20, 60, text='Aquí verás cada paso\nde tu próximo servicio.', anchor='nw',
                               fill=p['muted'], font=fuente(win, 13))
        else:
            canvas.create_line(18, 18, 18, 252, fill=p['border'], width=2)
            for i, (_, texto) in enumerate(pasos):
                y = 18+i*38
                color = p['success'] if i < indice else p['accent'] if i == indice else p['border']
                canvas.create_oval(11, y-7, 25, y+7, fill=color, outline=p['bg'], width=2)
                canvas.create_text(38, y, text=texto, anchor='w', fill=p['text'] if i<=indice else p['muted'],
                                   font=fuente(win, 10, i==indice))
        habilitado = simulacion.get() and bool(actual)
        s = actual.get('estado')
        for boton, condicion in [(cotizar_btn, s in ('pendiente','cotizada')),
                                  (avanzar_btn, etapa in avance.ETAPAS[:-1]),
                                  (iniciar_btn, s=='cotizacion_aceptada'), (finalizar_btn, s=='en_proceso')]:
            boton.state(['!disabled'] if habilitado and condicion else ['disabled'])
        ver.state(['!disabled'] if actual else ['disabled'])

    def elegir(event=None):
        seleccion[0] = solicitudes.get(combo.get())
        actual.clear()
        if seleccion[0]:
            actual.update(datos.obtener_solicitud(seleccion[0]) or {})
        if actual:
            a = avance.obtener(actual['id'])
            titulo.configure(text=actual['servicio'])
            persona.configure(text=actual['trabajador'])
            estado.configure(text=a['titulo'])
            detalle.configure(text=f"Solicitud #{actual['numero']} · {actual['fecha']}\n"+
                              (dinero(actual['importe'])+' acordados' if actual.get('importe') is not None else 'Precio pendiente de cotización'))
            notas.configure(text='Último movimiento\n'+(actual['movimientos'][-1]['detalle'] if actual['movimientos'] else 'Solicitud creada'))
        else:
            titulo.configure(text='Tu próximo servicio empieza aquí')
            persona.configure(text='Compara perfiles y elige a tu profesional.')
            estado.configure(text='Todavía no hay solicitudes')
            detalle.configure(text='La cotización se revisa antes de confirmar.')
            notas.configure(text='El mapa muestra cartografía real. Un recorrido de ejemplo no es GPS de un profesional conectado.')
        dibujar()
        mapa.programar()

    def actualizar(event=None):
        try:
            registros = datos.obtener_solicitudes()
            solicitudes.clear()
            solicitudes.update({f"#{s['numero']} · {s['servicio']}":s['id'] for s in registros})
            combo.configure(values=list(solicitudes))
            etiqueta = next((k for k,v in solicitudes.items() if v==seleccion[0]), next(iter(solicitudes), ''))
            combo.set(etiqueta)
            elegir()
        except (ValueError, OSError, datos.sqlite3.Error) as e:
            aviso_error(win, e)

    def cambiar(nuevo):
        if not actual or not simulacion.get():
            return
        if not messagebox.askyesno('Avance de ejemplo', '¿Marcar como '+datos.ESTADOS[nuevo]+' en esta demostración?', parent=win.winfo_toplevel()):
            return
        try:
            datos.actualizar_estado(actual['id'], nuevo)
        except (ValueError, OSError, datos.sqlite3.Error) as e:
            aviso_error(win, e); return
        actualizar(); notificar_cambio(win)

    def avanzar_demo():
        if not actual or not simulacion.get():
            return
        try:
            avance.avanzar(actual['id'])
        except (ValueError, OSError, datos.sqlite3.Error) as e:
            aviso_error(win, e); return
        actualizar(); notificar_cambio(win)

    def cotizar():
        if actual and simulacion.get():
            abrir_cotizacion(win, actual['id'])

    combo.bind('<<ComboboxSelected>>', elegir)
    canvas.bind('<Configure>', dibujar)
    win.actualizar_tema = dibujar
    win.actualizar, win.canvas, win.mapa = actualizar, canvas, mapa
    def seleccionar_solicitud(identificador):
        seleccion[0]=identificador
        actualizar()
    win.seleccionar_solicitud=seleccionar_solicitud
    win.simulacion, win.avanzar_demo = simulacion, avanzar_demo
    win.ver_mapa = mapa.activar
    win.ver_avance = lambda: (actualizar(), mapa.activar())
    win.bind('<<DatosActualizados>>', actualizar)
    reloj = [None]
    def refrescar():
        if win.winfo_viewable(): actualizar()
        reloj[0] = win.after(4000, refrescar)
    def cerrar(event):
        if event.widget is win and reloj[0]:
            win.after_cancel(reloj[0]); reloj[0] = None
    win.bind('<Destroy>', cerrar, add='+')
    reloj[0] = win.after(4000, refrescar)
    actualizar()
    mapa.activar()
    return win


def abrir_cotizacion(parent, solicitud_id):
    solicitud = datos.obtener_solicitud(solicitud_id)
    if not solicitud:
        aviso_error(parent, ValueError('No se encontró la solicitud.'))
        return
    win = crear_ventana(parent, 'Cotización de ejemplo', 820, 760)
    frame, win.scroll_canvas = area_desplazable(win)
    card = Superficie(frame, padding=24)
    card.pack(fill='x', padx=18, pady=18)
    body = card.cuerpo
    Texto(body, 'Una propuesta clara.', 22, negrita=True).pack(anchor='w')
    Texto(body, 'Prestador de ejemplo · No se realiza ningún cobro.', 10, 'muted').pack(anchor='w', pady=(8,16))
    valores = [tk.StringVar(value=str((solicitud.get('estimacion') or {}).get('mano_obra',0))), tk.StringVar(value='0')]
    for titulo, variable in zip(('Mano de obra (MXN)', 'Materiales acordados (MXN)'), valores):
        Texto(body, titulo, 10, negrita=True).pack(anchor='w')
        ttk.Entry(body, textvariable=variable, width=1).pack(fill='x', pady=(6,14))
    materiales = tk.BooleanVar(value=False)
    ttk.Checkbutton(body, text='El total incluye los materiales desglosados', variable=materiales).pack(anchor='w', pady=(0,14))
    Texto(body, 'Qué incluye y qué queda fuera', 10, negrita=True).pack(anchor='w')
    condiciones = tk.Text(body, height=4, wrap='word', font=fuente(win,10), padx=10, pady=10)
    condiciones.pack(fill='x', pady=(6,14))
    aviso = Texto(body, '', 10, 'muted', wraplength=600)
    aviso.pack(anchor='w', pady=(0,16))
    def calcular(*args):
        try:
            mano, mat = [datos._dinero_centavos(v.get()) for v in valores]
            plan = datos.obtener_plan(solicitud['trabajador_id'])
            porcentaje = plan['porcentaje']
            d = datos.desglosar_importe((mano+mat)/100, porcentaje, materiales=mat/100)
            aviso.configure(text=f"Total: {dinero(d['total'])} · Comisión: {dinero(d['comision'])}\nLa comisión solo se calcula sobre la mano de obra.")
        except ValueError:
            aviso.configure(text='Escribe importes válidos en pesos mexicanos.')
    for v in valores: v.trace_add('write', calcular)
    def guardar():
        try:
            mano, mat = [datos._dinero_centavos(v.get()) for v in valores]
            datos.registrar_cotizacion(solicitud_id, (mano+mat)/100, materiales.get(), condiciones.get('1.0','end').strip(),
                                      materiales=mat/100, mano_obra=mano/100)
        except (ValueError, OSError, datos.sqlite3.Error) as e:
            aviso_error(win,e); return
        from .ui import cerrar_vista
        cerrar_vista(win); notificar_cambio(parent)
    Boton(body, 'Guardar cotización', guardar, principal=True).pack(fill='x')
    calcular()
    return win
