"""Inicio del cliente y demostración del modelo de negocio del equipo."""
import tkinter as tk
from tkinter import ttk, messagebox
from ..core import datos
from .ui import (
    crear_ventana, tarjeta, etiqueta, aviso_error, notificar_cambio,
    dinero, fecha_corta, cargar_logo, dibujar_degradado, ACENTO, FONDO, TEXTO, GRIS, VERDE, AZUL,
)


def construir_inicio(parent, abrir_catalogo, abrir_solicitudes, abrir_seguimiento, mostrar_pestanas=True):
    from .inicio_mapa import InicioMapa
    from .negocio import construir_negocio
    frame=ttk.Frame(parent)
    cliente=InicioMapa(frame,abrir_catalogo,abrir_solicitudes,abrir_seguimiento)
    negocio=construir_negocio(frame)
    vistas={'cliente':cliente,'negocio':negocio}
    def mostrar_vista(nombre='cliente'):
        for v in vistas.values():v.pack_forget()
        vistas.get(nombre,cliente).pack(fill='both',expand=True)
        if nombre=='negocio':negocio.actualizar()
    def actualizar(event=None):
        cliente.actualizar()
        if negocio.winfo_viewable():negocio.actualizar()
    frame.cliente=cliente
    frame.mostrar_vista=mostrar_vista
    frame.actualizar=actualizar
    for nombre in ('apartados','proveedor_combo','agenda','importe_simulador'):
        if hasattr(negocio,nombre):setattr(frame,nombre,getattr(negocio,nombre))
    mostrar_vista()
    return frame


def open_win_home(parent):
    win = crear_ventana(parent, "Inicio", 1100, 740)
    from .win_list import open_win_list
    from .win_table import open_win_table
    from .win_canvas import open_win_canvas
    frame = construir_inicio(win, lambda categoria=None: open_win_list(win, categoria),
                             lambda: open_win_table(win), lambda identificador=None: open_win_canvas(win,identificador))
    frame.pack(fill="both", expand=True)
    win.scroll_canvas = frame.cliente.scroll_canvas
    win.bind("<<DatosActualizados>>", frame.actualizar)
    return win


def abrir_centro_ayuda(parent,seccion='seguridad'):
    import json
    from tkinter import filedialog,simpledialog
    from tkinter.scrolledtext import ScrolledText
    from ..core import politicas,perfiles
    from .ui import cerrar_vista,encabezado
    win=crear_ventana(parent,'Ayuda y seguridad',1060,760)
    frame=ttk.Frame(win,padding=22);frame.pack(fill='both',expand=True)
    encabezado(frame,'Ayuda y seguridad','Reglas claras para clientes y prestadores. Marco federal de México y revisión local por oficio.')
    acciones=ttk.Frame(frame);acciones.pack(fill='x',pady=(0,12))
    ttk.Button(acciones,text='Registrar un problema',style='Primary.TButton',command=lambda:abrir_reporte(win)).pack(side='left')
    ttk.Button(acciones,text='Ver reportes locales',command=lambda:ver_reportes()).pack(side='left',padx=8)
    ttk.Button(acciones,text='Cerrar',command=lambda:cerrar_vista(win)).pack(side='right')
    lugar=ttk.Frame(frame);lugar.pack(fill='x',pady=(0,12))
    ttk.Label(lugar,text='Entidad de consulta').pack(side='left',padx=(0,10))
    estado=ttk.Combobox(lugar,values=politicas.ESTADOS_MEXICO,state='readonly',width=24)
    estado.set('Guanajuato');estado.pack(side='left')
    ttk.Label(lugar,text='Las reglas federales cubren las 32 entidades. Los requisitos locales varían.',style='Small.TLabel',wraplength=520).pack(side='left',padx=12)
    pie=ttk.Frame(frame);pie.pack(side='bottom',fill='x',pady=(10,0))
    ttk.Button(pie,text='Exportar datos locales',command=lambda:exportar()).pack(side='left')
    ttk.Button(pie,text='Borrar datos locales',style='Danger.TButton',command=lambda:borrar()).pack(side='left',padx=8)
    ttk.Label(pie,text='Versión '+politicas.VERSION,style='Small.TLabel').pack(side='right')
    cuerpo=ttk.Frame(frame);cuerpo.pack(fill='both',expand=True)
    opciones=tk.Listbox(cuerpo,font=('Segoe UI',10),width=27,activestyle='none',relief='flat',bg='white',exportselection=False,selectbackground='#DBEAFE',selectforeground='#111827')
    opciones.pack(side='left',fill='y',padx=(0,14))
    texto=ScrolledText(cuerpo,wrap='word',font=('Segoe UI',11),relief='flat',padx=16,pady=14)
    texto.pack(side='left',fill='both',expand=True)
    claves=list(politicas.DOCUMENTOS)
    for titulo,_ in politicas.DOCUMENTOS.values():opciones.insert('end',titulo)
    def escribir(valor):
        texto.configure(state='normal');texto.delete('1.0','end');texto.insert('1.0',valor);texto.configure(state='disabled')
    def elegir(event=None):
        seleccion=opciones.curselection()
        if not seleccion:return
        titulo,contenido=politicas.DOCUMENTOS[claves[seleccion[0]]]
        nota=f"\n\nPara {estado.get()}: revisa también las reglas del municipio y los permisos del oficio. Esta selección no acredita una revisión de su legislación local."
        escribir(titulo+'\n\n'+contenido+nota)
    def ver_reportes():
        try:reportes=perfiles.obtener_reportes()
        except (OSError,datos.sqlite3.Error) as error:aviso_error(win,error);return
        texto_reportes='Reportes guardados en esta computadora\n\nNo se enviaron a una central de atención. Si hay peligro inmediato, llama al 911.\n\n'
        texto_reportes+='\n\n'.join(f"#{r['id'][:8].upper()} · {r['motivo']}\n{r['estado']}\n{r['descripcion']}" for r in reportes) if reportes else 'Todavía no hay reportes.'
        escribir(texto_reportes)
    def exportar():
        if not messagebox.askyesno('Exportar datos','El archivo contiene los servicios de la cuenta abierta o del modo invitado, incluidos contactos y domicilios. No incluye los datos de acceso ni el perfil. Guárdalo en un lugar privado. ¿Continuar?',parent=win.winfo_toplevel()):return
        ruta=filedialog.asksaveasfilename(parent=win.winfo_toplevel(),initialfile='ofivanta_datos_locales.json',defaultextension='.json',filetypes=[('Archivo JSON','*.json')])
        if not ruta:return
        try:
            with open(ruta,'w',encoding='utf-8') as archivo:json.dump(perfiles.exportar_datos(),archivo,ensure_ascii=False,indent=2)
        except (OSError,datos.sqlite3.Error) as error:aviso_error(win,error);return
        messagebox.showinfo('Datos exportados','Guarda este archivo de forma privada. No lo subas al repositorio.',parent=win.winfo_toplevel())
    def borrar():
        confirmacion=simpledialog.askstring('Borrar datos de servicios','Escribe BORRAR para eliminar los servicios de la cuenta abierta o del modo invitado. No se borran la cuenta, el perfil, otras cuentas ni los respaldos.',parent=win.winfo_toplevel())
        if confirmacion is None:return
        if confirmacion!='BORRAR':aviso_error(win,ValueError('No se borró nada. La confirmación debe ser BORRAR.'));return
        if not messagebox.askyesno('Confirmar eliminación','¿Eliminar los datos locales indicados? Esta acción no tiene deshacer dentro de la app.',parent=win.winfo_toplevel()):return
        try:
            perfiles.borrar_datos(confirmacion)
            servidor=getattr(win._root(),'_ubicaciones',None)
            if servidor:servidor.revocar_todo()
        except (ValueError,OSError,datos.sqlite3.Error) as error:aviso_error(win,error);return
        notificar_cambio(win);escribir('Los datos locales indicados se eliminaron. El catálogo de ejemplo sigue disponible. Las exportaciones y copias de seguridad no cambian.')
    opciones.bind('<<ListboxSelect>>',elegir);estado.bind('<<ComboboxSelected>>',elegir)
    opciones.selection_set(claves.index(seccion) if seccion in claves else 0);elegir()
    win.ver_reportes=ver_reportes
    return win


def abrir_reporte(parent,solicitud_id=None,trabajador_id=None,resena_id=None):
    from ..core import politicas,perfiles
    from tkinter.scrolledtext import ScrolledText
    from .ui import cerrar_vista,encabezado
    win=crear_ventana(parent,'Registrar un problema',900,700)
    frame=ttk.Frame(win,padding=22);frame.pack(fill='both',expand=True)
    encabezado(frame,'Registrar un problema','Este reporte se guarda en la computadora. No se envía automáticamente a soporte ni a emergencias.')
    ttk.Label(frame,text='Si existe peligro inmediato en México, llama al 911. No esperes una respuesta de esta app.',style='Accent.TLabel',wraplength=850).pack(anchor='w',pady=(0,16))
    if solicitud_id:ttk.Label(frame,text='Solicitud #'+solicitud_id[:8].upper()).pack(anchor='w',pady=(0,12))
    ttk.Label(frame,text='Motivo').pack(anchor='w')
    motivo=ttk.Combobox(frame,values=politicas.MOTIVOS,state='readonly');motivo.current(5 if resena_id else 0);motivo.pack(fill='x',pady=(6,16))
    ttk.Label(frame,text='Describe lo ocurrido. No incluyas contraseñas, tarjetas o datos sensibles.').pack(anchor='w')
    descripcion=ScrolledText(frame,height=7,wrap='word',font=('Segoe UI',11));descripcion.pack(fill='both',expand=True,pady=10)
    pie=ttk.Frame(frame);pie.pack(fill='x',pady=(10,0))
    def guardar():
        try:rid=perfiles.guardar_reporte(motivo.get(),descripcion.get('1.0','end').strip(),solicitud_id,trabajador_id,resena_id)
        except (ValueError,OSError,datos.sqlite3.Error) as error:aviso_error(win,error);return
        notificar_cambio(win)
        messagebox.showinfo('Reporte guardado localmente','Folio #'+rid[:8].upper()+'. Quedó en esta computadora; nadie lo recibió de forma remota. Puedes verlo en Ayuda y seguridad.',parent=win.winfo_toplevel())
        cerrar_vista(win)
    ttk.Button(pie,text='Guardar reporte local',style='Primary.TButton',command=guardar).pack(side='left')
    ttk.Button(pie,text='Cancelar',command=lambda:cerrar_vista(win)).pack(side='right')
    return win
