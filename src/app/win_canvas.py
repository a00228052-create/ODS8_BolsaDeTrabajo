"""Seguimiento del trabajo y controles de simulación del prestador."""
import tkinter as tk
import base64
import math
import time
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from tkinter import ttk, messagebox
from ..core import datos, mapa as mosaicos
from ..core.ubicaciones import ServicioUbicaciones
from .ui import cerrar_vista, crear_ventana, encabezado, tarjeta, etiqueta, aviso_error, notificar_cambio, fecha_legible, fecha_corta, dinero, FONDO, VERDE, GRIS, TEXTO, BORDE


def open_win_canvas(parent, solicitud_id=None):
    from .seguimiento_cliente import construir_seguimiento
    return construir_seguimiento(parent, solicitud_id)


class MapaServicio:
    def __init__(self,parent,solicitud,elegir,compacto=False):
        from .diseno import paleta
        self.parent=parent;self.solicitud=solicitud
        self.centro=(21.122,-101.68);self.zoom=13
        self.imagenes={};self.originales={};self.marcadores_demo=[];self.pendientes={};self.fallos={};self.cerrado=False
        self.ejecutor=ThreadPoolExecutor(max_workers=2,thread_name_prefix='mapa_ofivanta')
        self.cache=mosaicos.CacheMapa(datos.DB_path.parent/'cache_mapa')
        self.conectado=False;self.puntos={};self.arrastre=None;self.arrastre_real=False
        self.ultimo=None;self.paso=0;self.dibujado=None
        cabecera=ttk.Frame(parent,padding=(16,12));cabecera.pack(fill='x')
        ttk.Label(cabecera,text='Mapa del servicio',style='Subtitle.TLabel').pack(anchor='w')
        self.detalle=ttk.Label(cabecera,text='',style='Muted.TLabel',wraplength=400);self.detalle.pack(anchor='w',pady=(5,8))
        acciones=ttk.Frame(cabecera);acciones.pack(fill='x')
        ttk.Button(acciones,text='Mi GPS',style='Primary.TButton',command=lambda:self.compartir('cliente')).pack(side='left',padx=(0,6))
        ttk.Button(acciones,text='GPS prestador demo',command=lambda:self.compartir('prestador')).pack(side='left',padx=(0,6))
        ttk.Button(acciones,text='Detener GPS',command=self.detener).pack(side='left')
        if compacto:cabecera.pack_forget()
        opciones=ttk.Frame(parent,padding=(16,0,16,8));opciones.pack(fill='x')
        ttk.Button(opciones,text='+',width=3,command=lambda:self.cambiar_zoom(1)).pack(side='left')
        ttk.Button(opciones,text='−',width=3,command=lambda:self.cambiar_zoom(-1)).pack(side='left',padx=4)
        ttk.Button(opciones,text='México',command=self.mexico).pack(side='left',padx=4)
        ttk.Button(opciones,text='Centrar GPS',command=self.centrar).pack(side='left',padx=4)
        self.demo=tk.BooleanVar(value=False)
        if not compacto:
            ttk.Checkbutton(parent,text='Recorrido de ejemplo',variable=self.demo,command=self.cambiar_demo).pack(anchor='w',padx=16,pady=(0,8))
        self.lienzo=tk.Canvas(parent,bg=paleta(parent)['bg'],highlightthickness=0,height=300)
        self.lienzo.pack(fill='both',expand=True,padx=16)
        self.lienzo.bind('<Configure>',lambda e:self.programar())
        self.lienzo.bind('<ButtonPress-1>',self.iniciar_arrastre)
        self.lienzo.bind('<B1-Motion>',self.arrastrar)
        self.lienzo.bind('<ButtonRelease-1>',self.terminar_arrastre)
        self.lienzo.bind('<MouseWheel>',lambda e:self.rueda(e))
        self.estado=ttk.Label(parent,text='Arrastra el mapa o usa + y − para acercarte.',style='Small.TLabel',wraplength=400)
        self.estado.pack(anchor='w',padx=16,pady=(6,0))
        pie=ttk.Frame(parent,padding=(16,5,16,10));pie.pack(fill='x')
        credito=ttk.Label(pie,text=mosaicos.ATRIBUCION,foreground='#2563EB',cursor='hand2')
        credito.pack(anchor='w');credito.bind('<Button-1>',lambda e:webbrowser.open('https://www.openstreetmap.org/copyright'))
        nota=ttk.Label(pie,text='GPS opcional de este equipo. Marcadores y recorridos de ejemplo no son prestadores conectados.',
                  style='Small.TLabel',wraplength=400)
        nota.pack(anchor='w')
        def ajustar_textos(event):
            if event.widget is parent:
                ancho=max(200,event.width-32)
                for label in (self.detalle,self.estado,nota):label.configure(wraplength=ancho)
        parent.bind('<Configure>',ajustar_textos,add='+')
        parent.bind('<Destroy>',self.cerrar,add='+')
        parent.actualizar_tema=self.actualizar_tema
        self.reloj=parent.after(150,self.refrescar)

    def actualizar_tema(self):
        from .diseno import paleta
        self.lienzo.configure(bg=paleta(self.parent)['bg'])
        for clave,bruto in list(self.originales.items()):
            self.imagenes[clave]=self.crear_imagen(bruto)
        self.programar()

    def crear_imagen(self,bruto):
        if getattr(self.parent._root(),'_modo_oscuro',False):bruto=mosaicos.estilo_nocturno(bruto)
        return tk.PhotoImage(master=self.lienzo,data=base64.b64encode(bruto).decode('ascii'))

    def mostrar_ejemplos(self,ofertas):
        nuevos=[(21.122+(i%3-1)*.012,-101.68+(i//3-.5)*.025,
            f"${t.get('precio_servicio',0):.0f}/servicio" if t.get('modalidad')=='servicio' else
            f"${t.get('tarifa_hora',0):.0f}/h") for i,t in enumerate(ofertas[:6])]
        if nuevos == self.marcadores_demo:return
        self.marcadores_demo=nuevos
        self.programar()

    def servidor(self):
        raiz=self.parent._root()
        if not hasattr(raiz,'_ubicaciones'):
            raiz._ubicaciones=ServicioUbicaciones()
            servidor = raiz._ubicaciones
            def cerrar(event):
                if event.widget is raiz:servidor.cerrar()
            raiz.bind('<Destroy>',cerrar,add='+')
        return raiz._ubicaciones

    def activar(self):
        self.conectado=True;self.programar()

    def compartir(self,rol):
        s=self.solicitud()
        if not s:
            messagebox.showinfo('Primero una solicitud','Elige una solicitud confirmada o en proceso para compartir ubicación.',parent=self.parent.winfo_toplevel());return
        try:url=self.servidor().crear_sesion(s['id'],rol)
        except (ValueError,OSError,datos.sqlite3.Error) as error:aviso_error(self.parent,error);return
        if not webbrowser.open(url):
            messagebox.showinfo('Abre el navegador','No se pudo abrir el navegador. Inténtalo de nuevo desde la app.',parent=self.parent.winfo_toplevel())

    def detener(self):
        self.servidor().revocar_todo();self.puntos={};self.demo.set(False);self.programar()
        self.estado.configure(text='Ubicación detenida y retirada. Los permisos del navegador se administran en su configuración.')

    def centrar(self):
        if not self.puntos:
            self.estado.configure(text='Todavía no hay GPS reciente. Pulsa Compartir mi ubicación y autoriza el navegador.');return
        punto=next(iter(self.puntos.values()));self.centro=(punto['latitud'],punto['longitud']);self.zoom=15;self.programar()

    def mexico(self):self.centro=(23.63,-102.55);self.zoom=4;self.programar()
    def cambiar_demo(self):
        if self.demo.get():
            self.servidor().revocar_todo();self.puntos={};self.centro=(21.122,-101.68);self.zoom=14
        self.programar()
    def cambiar_zoom(self,cambio):self.zoom=max(2,min(18,self.zoom+cambio));self.programar()
    def rueda(self,event):self.cambiar_zoom(1 if event.delta>0 else -1);return 'break'
    def iniciar_arrastre(self,event):self.arrastre=(event.x,event.y,*mosaicos.proyectar(*self.centro,self.zoom))
    def arrastrar(self,event):
        if not self.arrastre:return
        x,y,cx,cy=self.arrastre
        limite=256*2**self.zoom
        self.centro=mosaicos.coordenadas(cx-(event.x-x),max(1,min(limite-1,cy-(event.y-y))),self.zoom)
        self.programar()
    def terminar_arrastre(self,event):self.arrastre=None

    def programar(self):
        if self.cerrado:return
        if self.dibujado:self.parent.after_cancel(self.dibujado)
        self.dibujado=self.parent.after(90,self.dibujar)

    def refrescar(self):
        if self.cerrado:return
        cambios=False
        for clave,futuro in list(self.pendientes.items()):
            if futuro.done():
                self.pendientes.pop(clave)
                try:
                    bruto=futuro.result();self.originales[clave]=bruto
                    imagen=self.crear_imagen(bruto)
                    self.imagenes[clave]=imagen
                except Exception:self.fallos[clave]=time.monotonic()+30
                cambios=True
        if self.parent.winfo_viewable():
            visibles=getattr(self,'visibles',set())
            if self.conectado and any(k not in self.imagenes and k not in self.pendientes and self.fallos.get(k,0)<=time.monotonic() for k in visibles):
                cambios=True
            s=self.solicitud()
            self.detalle.configure(text=f"#{s['numero']} · {s['servicio']} con {s['trabajador']} · {s['estado_texto']}" if s else 'Puedes explorar México. Para GPS, elige una solicitud confirmada o en proceso.')
            servidor=getattr(self.parent._root(),'_ubicaciones',None)
            try:nuevos=servidor.posiciones(s.get('id')) if servidor and s else {}
            except (OSError,datos.sqlite3.Error):
                nuevos={};self.estado.configure(text='No se pudo consultar el seguimiento. Inténtalo de nuevo.')
            if nuevos!=self.puntos:self.puntos=nuevos;cambios=True
            if nuevos and self.demo.get():self.demo.set(False)
            if self.demo.get() and not getattr(self.parent._root(),'_reducir_movimiento',False):self.paso+=.12;cambios=True
            if self.conectado and not self.imagenes:cambios=True
        if cambios:self.programar()
        self.reloj=self.parent.after(450,self.refrescar)

    def dibujar(self):
        self.dibujado=None
        if self.cerrado or not self.parent.winfo_viewable():return
        from .diseno import paleta
        p=paleta(self.parent)
        canvas=self.lienzo;canvas.delete('all')
        ancho,alto=canvas.winfo_width(),canvas.winfo_height()
        if ancho<60 or alto<60:return
        cx,cy=mosaicos.proyectar(*self.centro,self.zoom)
        x0,y0=cx-ancho/2,cy-alto/2
        visibles=set()
        if self.conectado:
            for tx in range(math.floor(x0/256),math.floor((x0+ancho)/256)+1):
                for ty in range(math.floor(y0/256),math.floor((y0+alto)/256)+1):
                    if not 0<=ty<2**self.zoom:continue
                    clave=(self.zoom,tx%(2**self.zoom),ty);visibles.add(clave)
                    px,py=tx*256-x0,ty*256-y0
                    if clave in self.imagenes:canvas.create_image(px,py,image=self.imagenes[clave],anchor='nw')
                    else:
                        canvas.create_rectangle(px,py,px+256,py+256,fill=p['raised'],outline=p['border'])
                        if clave not in self.pendientes and len(self.pendientes)<10 and self.fallos.get(clave,0)<=time.monotonic():
                            self.pendientes[clave]=self.ejecutor.submit(self.cache.obtener,*clave)
        self.visibles=visibles
        if len(self.imagenes)>60:
            self.imagenes={k:v for k,v in self.imagenes.items() if k in visibles}
            self.originales={k:v for k,v in self.originales.items() if k in visibles}
        def pin(lat,lon,color,texto):
            x,y=mosaicos.proyectar(lat,lon,self.zoom);x-=x0;y-=y0
            canvas.create_oval(x-13,y-13,x+13,y+13,fill=color,outline='white',width=3)
            etiqueta=canvas.create_text(x,y-30,text=texto,fill='white',font=('Segoe UI',10,'bold'),width=220)
            caja=canvas.bbox(etiqueta)
            if caja:
                from .diseno import redondo
                fondo=redondo(canvas,caja[0]-8,caja[1]-6,caja[2]-caja[0]+16,caja[3]-caja[1]+12,10,fill='#101A2D',outline='#2C4669')
                canvas.tag_raise(etiqueta,fondo)
        for lat,lon,nombre in self.marcadores_demo:pin(lat,lon,'#46DCC6',nombre+' · ejemplo')
        for rol,punto in self.puntos.items():
            pin(punto['latitud'],punto['longitud'],'#2563EB' if rol=='cliente' else '#059669','GPS cliente' if rol=='cliente' else 'GPS dispositivo prestador demo')
        if self.demo.get():
            camino=[(21.129,-101.690),(21.126,-101.688),(21.124,-101.685),(21.122,-101.683),(21.119,-101.680),(21.117,-101.678)]
            puntos=[]
            for lat,lon in camino:
                x,y=mosaicos.proyectar(lat,lon,self.zoom);puntos.extend((x-x0,y-y0))
            canvas.create_line(*puntos,fill='#4EE6D2',width=5,smooth=True)
            avance=(self.paso*.05)%1*(len(camino)-1);indice=min(int(avance),len(camino)-2);t=avance-indice
            lat=camino[indice][0]*(1-t)+camino[indice+1][0]*t;lon=camino[indice][1]*(1-t)+camino[indice+1][1]*t
            pin(lat,lon,'#5EE7C7','Prestador de ejemplo')
            self.estado.configure(text='SIMULACIÓN: este punto animado no es un trabajador real ni una ruta calculada.')
        elif self.puntos:
            precisiones=' · '.join(f"{rol}: ±{round(p['precision'])} m" for rol,p in self.puntos.items())
            self.estado.configure(text='GPS reciente de este dispositivo. '+precisiones+'. Centra el mapa para verlo.')
        elif visibles and not any(k in self.imagenes for k in visibles) and any(k in self.fallos for k in visibles):
            self.estado.configure(text='No se pudo cargar OpenStreetMap. Comprueba Internet; las solicitudes siguen disponibles.')
            canvas.create_text(ancho/2,alto/2,text='Sin conexión al mapa\nPuedes seguir usando las demás secciones.',fill=p['muted'],font=('Segoe UI',14),justify='center')
        else:self.estado.configure(text='Sin ubicación compartida o sin actualización reciente. Arrastra el mapa para explorar.')

    def cerrar(self,event):
        if event.widget is not self.parent:return
        self.cerrado=True
        if self.reloj:self.parent.after_cancel(self.reloj)
        if self.dibujado:self.parent.after_cancel(self.dibujado)
        self.ejecutor.shutdown(wait=False,cancel_futures=True)
