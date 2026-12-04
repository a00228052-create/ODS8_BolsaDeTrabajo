"""Colores y piezas pequeñas para que las ventanas se vean iguales."""
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import font as tkfont
import sqlite3
from pathlib import Path
from math import sqrt

FONDO = "#F5F7FB"
TEXTO = "#111827"
GRIS = "#64748B"
PRIMARIO = "#2563EB"
ACENTO = "#1D4ED8"
SUAVE = "#DBEAFE"
BORDE = "#E2E8F0"
AZUL = "#111827"
# Estos nombres se conservan para los archivos de las sesiones anteriores.
VERDE = PRIMARIO


def aplicar_estilo(parent):
    root = parent.winfo_toplevel()._root()
    if getattr(root, "_estilo_ofivanta", False):
        return
    root._estilo_ofivanta = True
    from .diseno import preparar_fuente
    familia = preparar_fuente(root)
    estilo = ttk.Style(root)
    estilo.theme_use("clam")
    tkfont.nametofont("TkDefaultFont", root=root).configure(family="Segoe UI", size=10)
    estilo.configure("TFrame", background=FONDO)
    estilo.configure("TLabel", background=FONDO, foreground=TEXTO, font=("Segoe UI",10))
    estilo.configure("Muted.TLabel", foreground=GRIS)
    estilo.configure("Title.TLabel", font=("Segoe UI",22,"bold"))
    estilo.configure("Subtitle.TLabel", font=("Segoe UI",12,"bold"))
    estilo.configure("Small.TLabel", font=("Segoe UI",9), foreground=GRIS)
    estilo.configure("Accent.TLabel", foreground=VERDE, font=("Segoe UI",11,"bold"))
    estilo.configure("Tab.TButton", padding=(18,10), borderwidth=0)
    estilo.configure("Active.Tab.TButton", background=SUAVE, foreground=PRIMARIO, borderwidth=0)
    estilo.map("Active.Tab.TButton", background=[("active","#BFDBFE")])
    estilo.configure("TButton", font=("Segoe UI",10), padding=(14,9), background="white", foreground=TEXTO, borderwidth=1)
    estilo.map("TButton", background=[("active","#EFF6FF")], foreground=[("disabled","#94A3B8")])
    estilo.configure("Primary.TButton", background=VERDE, foreground="white", borderwidth=0)
    estilo.map("Primary.TButton", background=[("disabled","#BDD0F5"),("active","#1D4ED8")], foreground=[("disabled","white")])
    estilo.configure("Accent.TButton", background=ACENTO, foreground="white", borderwidth=0)
    estilo.configure("Hero.TButton",background="white",foreground="#1E40AF",borderwidth=0,font=("Segoe UI",10,"bold"))
    estilo.map("Hero.TButton",background=[("active","#DBEAFE")],foreground=[("active","#1E40AF")])
    estilo.map("Accent.TButton", background=[("active","#1E40AF")], foreground=[("active","white")])
    estilo.configure("Danger.TButton", foreground="#B43E43")
    estilo.configure("TEntry", padding=7, fieldbackground="white")
    estilo.configure("TCombobox", padding=7, fieldbackground="white")
    estilo.map("TCombobox", fieldbackground=[("readonly","white")], foreground=[("readonly",TEXTO)])
    estilo.configure("TCheckbutton", background=FONDO, foreground=TEXTO)
    estilo.configure("Treeview", background="white", fieldbackground="white", foreground=TEXTO,
        rowheight=38, borderwidth=0, font=("Segoe UI",10))
    estilo.configure("Treeview.Heading", background="#F1F5F9", foreground=TEXTO,
        padding=(8,10), font=("Segoe UI",10,"bold"), relief="flat")
    estilo.map("Treeview", background=[("selected",SUAVE)], foreground=[("selected",TEXTO)])
    estilo.configure("TNotebook", background=FONDO, borderwidth=0)
    estilo.configure("TNotebook.Tab", background="#E8EEF8", foreground=TEXTO, padding=(20,11), font=("Segoe UI",10))
    estilo.map("TNotebook.Tab", background=[("selected","white")], foreground=[("selected",PRIMARIO)])
    estilo.configure("TLabelframe", background=FONDO, bordercolor=BORDE)
    estilo.configure("TLabelframe.Label", background=FONDO, foreground=GRIS)
    redondear_controles(root,estilo)
    for nombre, tamano, peso in [("TLabel",10,"normal"),("TButton",10,"normal"),("TEntry",10,"normal"),
            ("TCombobox",10,"normal"),("Title.TLabel",22,"bold"),("Subtitle.TLabel",12,"bold"),
            ("Small.TLabel",9,"normal"),("Accent.TLabel",11,"bold")]:
        estilo.configure(nombre, font=(familia,tamano,peso))
    tkfont.nametofont("TkDefaultFont",root=root).configure(family=familia,size=10)


def crear_ventana(parent, titulo, ancho=980, alto=650):
    aplicar_estilo(parent)
    raiz=parent._root()
    if hasattr(raiz,"navegador"):
        vista = raiz.navegador.crear(titulo)
        from .diseno import actualizar_colores
        vista.after_idle(lambda: actualizar_colores(vista) if vista.winfo_exists() else None)
        return vista
    win = tk.Toplevel(parent)
    win.title("Ofivanta | " + titulo)
    win.configure(bg=FONDO)
    icono = cargar_logo(win, 32)
    if icono is not None:
        win.iconphoto(False, icono)
        win._icono = icono
    ancho = min(ancho, win.winfo_screenwidth()-80)
    alto = min(alto, win.winfo_screenheight()-100)
    x = max(20, (win.winfo_screenwidth()-ancho)//2)
    y = max(20, (win.winfo_screenheight()-alto)//2-20)
    win.geometry(f"{ancho}x{alto}+{x}+{y}")
    win.minsize(min(ancho,680), min(alto,480))
    return win


def encabezado(parent, titulo, descripcion):
    box = ttk.Frame(parent)
    box.pack(fill="x", pady=(0,18))
    ttk.Label(box, text=titulo, style="Title.TLabel").pack(anchor="w")
    ttk.Label(box, text=descripcion, style="Muted.TLabel", wraplength=850).pack(anchor="w", pady=(5,0))


def area_desplazable(parent):
    area=ttk.Frame(parent)
    area.pack(fill="both",expand=True)
    canvas=tk.Canvas(area,bg=FONDO,highlightthickness=0)
    barra=ttk.Scrollbar(area,orient="vertical",command=canvas.yview)
    canvas.configure(yscrollcommand=barra.set)
    barra.pack(side="right",fill="y")
    canvas.pack(side="left",fill="both",expand=True)
    contenido=ttk.Frame(canvas,padding=(0,0,12,12))
    elemento=canvas.create_window((0,0),window=contenido,anchor="nw")
    contenido.bind("<Configure>",lambda e:canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>",lambda e:canvas.itemconfigure(elemento,width=e.width))
    return contenido,canvas


def tarjeta(parent, **kwargs):
    card=tk.Frame(parent,bg="white",**kwargs)
    try:
        fondo=parent.cget("background")
    except tk.TclError:
        fondo=FONDO
    lienzo=tk.Canvas(card,bg=fondo,highlightthickness=0)
    px=card.winfo_pixels(card.cget("padx"))
    py=card.winfo_pixels(card.cget("pady"))
    lienzo.place(x=-px,y=-py,relwidth=1,relheight=1,width=px*2,height=py*2)
    lienzo.tk.call("lower",lienzo._w)
    def dibujar(event=None):
        lienzo.delete("all")
        ancho,alto=lienzo.winfo_width(),lienzo.winfo_height()
        r=min(14,ancho/2,alto/2)
        puntos=[r,1,ancho-r,1,ancho-1,1,ancho-1,r,ancho-1,alto-r,
            ancho-1,alto-1,ancho-r,alto-1,r,alto-1,1,alto-1,1,alto-r,1,r,1,1]
        from .diseno import paleta
        lienzo.create_polygon(puntos,smooth=True,splinesteps=24,fill=paleta(card)['surface'],outline=paleta(card)['border'],width=1)
    lienzo.bind("<Configure>",dibujar)
    card._color_fondo='surface'
    def tema_tarjeta():
        from .diseno import paleta, color_fondo
        card.configure(bg=paleta(card)['surface'])
        lienzo.configure(bg=color_fondo(parent))
        dibujar()
    card.actualizar_tema=tema_tarjeta
    return card


def etiqueta(parent, texto, grande=False, color=TEXTO):
    return tk.Label(parent, text=texto, bg=parent.cget("background"), fg=color,
        font=("Segoe UI", 13 if grande else 10, "bold" if grande else "normal"), anchor="w", justify="left")


def aviso_error(win, error):
    if isinstance(error, sqlite3.Error):
        mensaje = "No se pudieron guardar o leer los datos. Cierra otras copias de la app e inténtalo de nuevo."
    else:
        mensaje = str(error)
    messagebox.showerror("Revisa estos datos", mensaje, parent=win.winfo_toplevel())


def notificar_cambio(parent):
    root = parent._root()
    def recorrer(widget):
        if widget == root or isinstance(widget, (tk.Toplevel,Pantalla)):
            widget.event_generate("<<DatosActualizados>>", when="tail")
        for hijo in widget.winfo_children():
            recorrer(hijo)
    recorrer(root)


def fecha_legible(valor):
    from datetime import datetime
    try:
        return datetime.fromisoformat(valor).astimezone().strftime("%d/%m/%Y %H:%M")
    except (ValueError,TypeError):
        return str(valor)


def dinero(valor):
    return f"${valor:,.2f}"


def fecha_corta(valor):
    from datetime import date
    try:
        return date.fromisoformat(valor).strftime("%d/%m/%Y")
    except (ValueError, TypeError):
        return str(valor)


def cargar_logo(parent, tamano=64):
    root=parent._root()
    if not hasattr(root,"_logos_ofivanta"):
        root._logos_ofivanta={}
    if tamano in root._logos_ofivanta:
        return root._logos_ofivanta[tamano]
    ruta = Path(__file__).resolve().parents[2] / "assets" / "ofivanta_logo_azul.png"
    compacto=ruta.with_name('ofivanta_logo_compacto.png')
    if tamano<=150 and compacto.exists():ruta=compacto
    if not ruta.exists():
        return None
    if not hasattr(root,"_logo_original"):
        root._logo_original=tk.PhotoImage(master=root,file=str(ruta))
    original = root._logo_original
    factor = max(1, round(original.width() / tamano))
    root._logos_ofivanta[tamano]=original.subsample(factor, factor)
    return root._logos_ofivanta[tamano]


def dibujar_degradado(canvas, inicio="#111827", final="#2563EB"):
    """Un fondo horizontal dibujado con tkinter, sin instalar bibliotecas."""
    ancho=max(1,canvas.winfo_width())
    alto=max(1,canvas.winfo_height())
    colores=[tuple(int(valor[i:i+2],16) for i in (1,3,5)) for valor in (inicio,final)]
    for paso in range(100):
        proporcion=paso/99
        rgb=[round(a+(b-a)*proporcion) for a,b in zip(*colores)]
        color='#{:02x}{:02x}{:02x}'.format(*rgb)
        canvas.create_rectangle(ancho*paso/100,0,ancho*(paso+1)/100+1,alto,fill=color,outline="")


def imagen_redonda(root, relleno, borde, radio=12):
    """Fondo pequeño que ttk estira conservando las esquinas redondas."""
    lado=radio*2+8
    imagen=tk.PhotoImage(master=root,width=lado,height=lado)
    for y in range(lado):
        distancia=radio-y-.5 if y<radio else y-(lado-radio)+.5 if y>=lado-radio else 0
        margen=round(radio-sqrt(max(0,radio*radio-distancia*distancia))) if distancia else 0
        imagen.put(borde,to=(margen,y,lado-margen,y+1))
        if 0<y<lado-1:
            imagen.put(relleno,to=(margen+1,y,lado-margen-1,y+1))
    return imagen


def redondear_controles(root, estilo):
    # Se mantienen ttk.Button, su teclado y sus funciones originales.
    from .diseno import paleta
    p=paleta(root)
    if not hasattr(root,'_fondos_botones'):root._fondos_botones=[]
    estilos=[
        ("TButton","white","#EFF6FF",BORDE,TEXTO),
        ("Primary.TButton",PRIMARIO,"#1D4ED8",PRIMARIO,"white"),
        ("Accent.TButton",ACENTO,"#1E40AF",ACENTO,"white"),
        ("Hero.TButton","white","#DBEAFE","white","#1E40AF"),
        ("Danger.TButton","#FFF1F2","#FFE4E6","#FECDD3","#9F1239"),
        ("Sidebar.TButton",AZUL,"#1E3A5F",AZUL,"white"),
        ("Selected.Sidebar.TButton","#1E3A5F","#234B78","#1E3A5F","white"),
        ("Tab.TButton","white","#EFF6FF",BORDE,TEXTO),
        ("Active.Tab.TButton",SUAVE,"#BFDBFE",SUAVE,PRIMARIO),
    ]
    for indice,(nombre,normal,activo,borde,texto) in enumerate(estilos):
        if nombre in ('TButton','Tab.TButton'):
            normal,activo,borde,texto=p['surface'],p['soft'],p['border'],p['text']
        elif nombre=='Active.Tab.TButton':
            normal,activo,borde,texto=p['soft'],p['raised'],p['soft'],p['accent']
        elif nombre=='Sidebar.TButton':normal,activo,borde=p['nav'],'#19336A',p['nav']
        elif nombre=='Selected.Sidebar.TButton':normal,activo,borde='#2563EB','#1D4ED8','#2563EB'
        elemento=f"OfivantaNativo{'Oscuro' if getattr(root,'_modo_oscuro',False) else 'Claro'}{indice}.border"
        if elemento not in estilo.element_names():
            imagenes=[imagen_redonda(root,normal,borde),imagen_redonda(root,activo,activo),
                      imagen_redonda(root,p['border'],p['border']),imagen_redonda(root,normal,p['accent'])]
            root._fondos_botones.extend(imagenes)
            estilo.element_create(elemento,"image",imagenes[0],("disabled",imagenes[2]),
                ("pressed",imagenes[1]),("active",imagenes[1]),("focus",imagenes[3]),border=12,padding=0,sticky="nsew")
        estilo.layout(nombre,[(elemento,{"sticky":"nsew","children":[
            ("Button.padding",{"sticky":"nsew","children":[("Button.label",{"sticky":"nsew"})]})]})])
        estilo.configure(nombre,foreground=texto,padding=(16,14),width=0,borderwidth=0,focusthickness=2,focuscolor=p['primary'])
        fondo=p['nav'] if "Sidebar" in nombre else p['bg']
        estilo.configure(nombre,background=fondo)
        estilo.map(nombre,background=[("disabled",fondo),("!disabled",fondo)])
        estilo.map(nombre,foreground=[("disabled",p['muted']),("active",texto),("!disabled",texto)])
    estilo.configure("Sidebar.TButton",anchor="center",padding=(6,7),font=(getattr(root,'fuente_app','Segoe UI'),9))
    estilo.configure("Selected.Sidebar.TButton",anchor="center",padding=(6,7),font=(getattr(root,'fuente_app','Segoe UI'),9))

    def adaptar_fondo(boton):
        if not isinstance(boton,(ttk.Button,ttk.Checkbutton,ttk.Radiobutton)):return
        nombre=boton.cget("style") or boton.winfo_class()
        if nombre.startswith("Fondo"):
            nombre=nombre.split(".",1)[1]
        padre=boton.master
        from .diseno import color_fondo
        color=color_fondo(padre)
        if isinstance(padre,tk.Canvas):
            # El botón de la portada usa un fondo azul cercano al degradado.
            color="#192B4D" if nombre=="Hero.TButton" else color
        variante="Fondo"+color.replace("#","")+"."+nombre
        if str(estilo.lookup(variante,'background')) != color:
            estilo.configure(variante,background=color)
            estilo.map(variante,background=[("disabled",color),("!disabled",color)])
        if str(boton.cget('style')) != variante:
            boton.configure(style=variante)

    root._adaptar_boton=adaptar_fondo
    if not getattr(root,'_adaptador_botones',False):
        for clase in ('TButton','TCheckbutton','TRadiobutton'):
            root.bind_class(clase,"<Map>",lambda evento=None:root._adaptar_boton(evento.widget) if evento is not None else None,add="+")
        root._adaptador_botones=True


def aplicar_tema(root, oscuro=False):
    from .diseno import paleta, actualizar_colores
    root._modo_oscuro=bool(oscuro)
    p=paleta(root)
    estilo=ttk.Style(root)
    for nombre in ('TFrame','TLabel','TCheckbutton','TRadiobutton','TLabelframe','TLabelframe.Label','TNotebook'):
        estilo.configure(nombre,background=p['bg'],foreground=p['text'])
    estilo.configure('Muted.TLabel',foreground=p['muted'])
    estilo.configure('Small.TLabel',foreground=p['muted'])
    estilo.configure('Accent.TLabel',foreground=p['accent'])
    for nombre in ('TEntry','TCombobox','TSpinbox'):
        estilo.configure(nombre,fieldbackground=p['surface'],background=p['surface'],foreground=p['text'],insertcolor=p['text'],padding=10,bordercolor=p['border'],lightcolor=p['border'],darkcolor=p['border'])
        estilo.map(nombre,fieldbackground=[('readonly',p['surface'])],foreground=[('readonly',p['text'])],bordercolor=[('focus',p['primary'])])
    root.option_add('*TCombobox*Listbox.background',p['surface'])
    root.option_add('*TCombobox*Listbox.foreground',p['text'])
    root.option_add('*TCombobox*Listbox.selectBackground',p['primary'])
    root.option_add('*TCombobox*Listbox.selectForeground','#FFFFFF')
    estilo.configure('Treeview',background=p['surface'],fieldbackground=p['surface'],foreground=p['text'])
    estilo.configure('Treeview.Heading',background=p['raised'],foreground=p['text'])
    estilo.map('Treeview',background=[('selected',p['soft'])],foreground=[('selected',p['text'])])
    estilo.configure('TNotebook.Tab',background=p['raised'],foreground=p['text'])
    estilo.map('TNotebook.Tab',background=[('selected',p['surface'])],foreground=[('selected',p['accent'])])
    redondear_controles(root,estilo)
    actualizar_colores(root)


class Pantalla(ttk.Frame):
    """Una sección dentro de la ventana principal."""
    def __init__(self,parent,navegador,titulo):
        super().__init__(parent)
        self.navegador=navegador
        self.titulo=titulo


class Navegador:
    def __init__(self,contenedor,al_cambiar=None):
        self.contenedor=contenedor
        self.al_cambiar=al_cambiar
        self.paginas={}
        self.historial=[]
        self.actual=None
        contenedor.rowconfigure(0,weight=1)
        contenedor.columnconfigure(0,weight=1)

    def crear(self,titulo):
        anterior=self.paginas.get(titulo)
        if anterior is not None:
            self.eliminar(anterior)
        pantalla=Pantalla(self.contenedor,self,titulo)
        self.paginas[titulo]=pantalla
        self.mostrar(pantalla)
        return pantalla

    def mostrar(self,pantalla):
        if self.actual is not None and self.actual.winfo_exists():
            self.actual.grid_remove()
        if pantalla in self.historial:
            self.historial=self.historial[:self.historial.index(pantalla)+1]
        else:
            self.historial.append(pantalla)
        pantalla.grid(row=0,column=0,sticky="nsew")
        pantalla.tkraise()
        self.actual=pantalla
        if self.al_cambiar:self.al_cambiar(pantalla.titulo)

    def volver(self):
        if len(self.historial)<2:return
        self.historial.pop()
        self.mostrar(self.historial[-1])

    def eliminar(self,pantalla):
        self.historial=[p for p in self.historial if p is not pantalla]
        if self.paginas.get(pantalla.titulo) is pantalla:
            self.paginas.pop(pantalla.titulo)
        if self.actual is pantalla:self.actual=None
        pantalla.destroy()

    def cerrar(self,pantalla):
        visible=self.actual is pantalla
        self.eliminar(pantalla)
        if visible and self.historial:self.mostrar(self.historial[-1])


def cerrar_vista(vista):
    if isinstance(vista,Pantalla):
        vista.navegador.cerrar(vista)
    else:
        vista.destroy()
