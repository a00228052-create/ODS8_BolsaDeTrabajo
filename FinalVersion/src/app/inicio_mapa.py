"""Espacio de solicitud: panel compacto junto al mapa, sin banner de página web."""
from datetime import date, timedelta
import tkinter as tk
from tkinter import ttk
from ..core import datos, precios
from .diseno import Boton, Icono, Superficie, Texto, marco, paleta
from .win_canvas import MapaServicio


class InicioMapa(tk.Frame):
    def __init__(self,parent,catalogo,solicitudes,seguimiento):
        super().__init__(parent,bg=paleta(parent)['bg'])
        self._color_fondo='bg'
        self.catalogo,self.solicitudes,self.seguimiento=catalogo,solicitudes,seguimiento
        self.servicios=datos.obtener_servicios()
        self.por_nombre={s['nombre']:s for s in self.servicios}
        self.oficio=tk.StringVar(value='Plomería')
        self.direccion=tk.StringVar()
        self.modalidad=tk.StringVar(value='Ahora')
        self.cobro=tk.StringVar(value='hora')
        self.horas=tk.StringVar(value='2')
        self.fecha=tk.StringVar(value=(date.today()+timedelta(days=1)).isoformat())
        self.horario=tk.StringVar(value='Por acordar')
        self.activa=None
        self.firma=None
        self.columnconfigure(0,weight=0,minsize=350)
        self.columnconfigure(1,weight=1)
        self.rowconfigure(0,weight=1)
        izquierda=marco(self)
        izquierda.grid(row=0,column=0,sticky='nsew',padx=(12,8),pady=8)
        self.scroll_canvas=tk.Canvas(izquierda,bg=paleta(self)['bg'],highlightthickness=0,width=340)
        self.scroll_canvas._color_fondo='bg'
        barra=ttk.Scrollbar(izquierda,orient='vertical',command=self.scroll_canvas.yview)
        self.scroll_canvas.configure(yscrollcommand=barra.set)
        barra.pack(side='right',fill='y');self.scroll_canvas.pack(side='left',fill='both',expand=True)
        contenido=marco(self.scroll_canvas)
        ventana=self.scroll_canvas.create_window((0,0),window=contenido,anchor='nw')
        contenido.bind('<Configure>',lambda e:self.scroll_canvas.configure(scrollregion=self.scroll_canvas.bbox('all')))
        self.scroll_canvas.bind('<Configure>',lambda e:self.scroll_canvas.itemconfigure(ventana,width=e.width))
        izquierda._scroll_target=self.scroll_canvas
        card=Superficie(contenido,padding=18)
        card.pack(fill='x')
        body=card.cuerpo
        Texto(body,'TU SIGUIENTE SERVICIO',9,'accent',negrita=True).pack(anchor='w')
        Texto(body,'¿Qué necesitas hoy?',21,negrita=True,wraplength=265).pack(anchor='w',pady=(8,6))
        Texto(body,'Busca un oficio y compara las opciones.',10,'muted',wraplength=275).pack(anchor='w',pady=(0,20))
        self._etiqueta(body,'El oficio')
        self.selector=ttk.Combobox(body,textvariable=self.oficio,values=list(self.por_nombre),state='readonly',width=1)
        self.selector.pack(fill='x',pady=(6,14));self.selector.bind('<<ComboboxSelected>>',lambda e:self._ofertas_mapa())
        self._etiqueta(body,'Dirección del servicio')
        self.entrada_direccion=ttk.Entry(body,textvariable=self.direccion,width=1)
        self.entrada_direccion.pack(fill='x',pady=(6,6))
        Texto(body,'Puedes completarla después de elegir.',8,'muted').pack(anchor='w',pady=(0,14))
        when=marco(body,'surface');when.pack(fill='x',pady=(0,12))
        for texto in ('Ahora','Programar'):
            ttk.Radiobutton(when,text=texto,variable=self.modalidad,value=texto,command=self._programar).pack(side='left',padx=(0,18))
        self.programacion=marco(body,'surface')
        Texto(self.programacion,'Fecha deseada (AAAA-MM-DD)',9,'muted').pack(anchor='w')
        ttk.Entry(self.programacion,textvariable=self.fecha,width=1).pack(fill='x',pady=(4,8))
        ttk.Combobox(self.programacion,textvariable=self.horario,values=datos.HORARIOS,state='readonly',width=1).pack(fill='x',pady=(0,12))
        self.tipo_pago=marco(body,'surface');self.tipo_pago.pack(fill='x')
        self._etiqueta(self.tipo_pago,'Cómo quieres comparar')
        opciones=marco(self.tipo_pago,'surface');opciones.pack(fill='x',pady=(8,10))
        for valor,titulo in [('hora','Por hora'),('servicio','Por servicio')]:
            ttk.Radiobutton(opciones,text=titulo,variable=self.cobro,value=valor,command=self._ofertas_mapa).pack(side='left',padx=(0,12))
        duracion=marco(self.tipo_pago,'surface');duracion.pack(fill='x',pady=(0,12))
        Texto(duracion,'Horas estimadas',10,'muted').pack(side='left')
        self.duracion=ttk.Spinbox(duracion,textvariable=self.horas,from_=.5,to=12,increment=.5,width=5,command=self._ofertas_mapa)
        self.duracion.pack(side='right');self.duracion.bind('<FocusOut>',lambda e:self._ofertas_mapa())
        self.aviso=Texto(body,'',9,'muted',wraplength=275);self.aviso.pack(anchor='w',pady=(0,8))
        Boton(body,'Comparar profesionales',self.solicitar_rapido,principal=True).pack(fill='x',pady=(0,12))
        Texto(body,'La estimación no es un cobro. Materiales y alcance se confirman en la cotización.',9,'muted',wraplength=275).pack(anchor='w')
        accesos=Superficie(contenido,padding=16)
        accesos.pack(fill='x',pady=(12,0))
        Texto(accesos.cuerpo,'Los más buscados',12,negrita=True).pack(anchor='w',pady=(0,10))
        for i,nombre in enumerate(('Plomería','Electricidad','Limpieza','Carpintería')):
            Boton(accesos.cuerpo,nombre,lambda n=nombre:self.elegir_oficio(n)).pack(fill='x',pady=3)
        self.derecha=marco(self)
        self.derecha.grid(row=0,column=1,sticky='nsew',padx=(0,12),pady=8)
        cab=marco(self.derecha);cab.pack(fill='x',padx=12,pady=(6,12))
        Texto(cab,'Servicios para tu casa',18,negrita=True).pack(anchor='w')
        self.resumen=Texto(cab,'León · mapa de ejemplo',10,'muted');self.resumen.pack(anchor='w',pady=(4,0))
        area=ttk.Frame(self.derecha);area.pack(fill='both',expand=True)
        self.mapa=MapaServicio(area,lambda:self.activa or {},lambda:None,compacto=True)
        self.mapa.activar()
        self.estado=Superficie(self.derecha,padding=16)
        self.estado.pack(fill='x',padx=12,pady=(8,0))
        self.actualizar()
        self.reloj=self.after(5000,self._refrescar)
        self.bind('<Destroy>',self._cerrar,add='+')

    def _etiqueta(self,parent,texto):
        return Texto(parent,texto,10,negrita=True).pack(anchor='w')

    def _programar(self):
        if self.modalidad.get()=='Programar':self.programacion.pack(fill='x',before=self.tipo_pago)
        else:self.programacion.pack_forget()

    def elegir_oficio(self,nombre):
        self.oficio.set(nombre);self._ofertas_mapa()

    def _ofertas_mapa(self):
        try:
            servicio=self.por_nombre.get(self.oficio.get())
            ofertas=precios.obtener_ofertas(servicio['id'] if servicio else None,horas=self.horas.get(),modalidad=self.cobro.get())
        except (ValueError,datos.sqlite3.Error) as e:
            self.aviso.configure(text=str(e));return False
        self.duracion.configure(state='disabled' if self.cobro.get()=='servicio' else 'normal')
        self.aviso.configure(text=f"{sum(o['disponible'] for o in ofertas)} opciones en el catálogo · tarifas de ejemplo")
        self.mapa.mostrar_ejemplos(ofertas)
        self.resumen.configure(text='León · posiciones ilustrativas; revisa la zona en cada perfil')
        return True

    def solicitar_rapido(self):
        servicio=self.por_nombre.get(self.oficio.get())
        if not servicio:
            self.aviso.configure(text='Primero elige un oficio.');return
        try:
            if not self._ofertas_mapa():return
            horas=float(precios.validar_horas(self.horas.get()))
            if not .5<=horas<=12:raise ValueError('Usa de media hora a doce horas.')
            fecha=date.fromisoformat(self.fecha.get()) if self.modalidad.get()=='Programar' else date.today()
            if fecha<date.today():raise ValueError('Elige una fecha de hoy en adelante.')
            if len(self.direccion.get())>250:raise ValueError('La dirección debe tener hasta 250 caracteres.')
        except ValueError as e:
            self.aviso.configure(text=str(e));return
        self._root()._solicitud_rapida={
            'servicio_id':servicio['id'],'domicilio':self.direccion.get().strip(),
            'fecha':fecha.isoformat(),'horario':self.horario.get() if self.modalidad.get()=='Programar' else 'Por acordar',
            'urgencia':'Normal' if self.modalidad.get()=='Programar' else 'Lo antes posible',
            'modalidad_cobro':self.cobro.get(),'horas_estimadas':horas}
        self._root()._preferencia_busqueda={'horas':horas,'modalidad':self.cobro.get()}
        return self.catalogo(servicio['id'])

    def actualizar(self):
        solicitudes=datos.obtener_solicitudes()
        self.activa=next((s for s in solicitudes if s['estado'] not in ('completada','cancelada')),None)
        if hasattr(self._root(),'actualizar_badge'):
            self._root().actualizar_badge(sum(s['estado'] not in ('completada','cancelada') for s in solicitudes))
        firma=(self.activa['id'],self.activa['estado']) if self.activa else None
        if firma!=self.firma or not self.estado.cuerpo.winfo_children():
            self.firma=firma
            for w in self.estado.cuerpo.winfo_children():w.destroy()
            body=self.estado.cuerpo
            Icono(body,'route' if self.activa else 'shield','#2563EB',40).pack(side='left',padx=(0,12))
            texto=marco(body,'surface');texto.pack(side='left',fill='x',expand=True)
            Texto(texto,self.activa['servicio'] if self.activa else 'Tú decides antes de confirmar',12,negrita=True).pack(anchor='w')
            Texto(texto,self.activa['estado_texto']+' · '+self.activa['trabajador'] if self.activa else 'Perfiles, tarifas y cotización en un mismo recorrido.',9,'muted',wraplength=450).pack(anchor='w',pady=(4,0))
            Boton(body,'Ver avance' if self.activa else 'Mis solicitudes',lambda:self.seguimiento(self.activa['id']) if self.activa else self.solicitudes()).pack(side='right')
        self._ofertas_mapa()

    def _refrescar(self):
        if self.winfo_viewable():self.actualizar()
        self.reloj=self.after(5000,self._refrescar)

    def _cerrar(self,event):
        if event.widget is self and self.reloj:self.after_cancel(self.reloj);self.reloj=None
