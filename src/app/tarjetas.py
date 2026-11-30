"""Listas nativas con tarjetas y selección, sin cuadrículas de hoja de cálculo."""
import tkinter as tk
from tkinter import ttk
from .diseno import Boton, Superficie, Texto, color_fondo, paleta, redondo


class TarjetaSeleccionable(Superficie):
    def __init__(self, parent, **kwargs):
        self.seleccionada = False
        super().__init__(parent, **kwargs)

    def dibujar(self):
        super().dibujar()
        if self.seleccionada and self.winfo_exists():
            redondo(self.fondo, 1, 1, max(1, self.fondo.winfo_width()-4),
                    max(1, self.fondo.winfo_height()-6), outline=paleta(self)['accent'], fill='', width=2)

    def seleccionar(self, activa):
        self.seleccionada = bool(activa)
        self.dibujar()


class ListaTarjetas(tk.Frame):
    """Control de selección compartido por búsqueda, solicitudes y cotizaciones.

    El modelo guarda todos los resultados; los widgets se crean por lotes para
    que un catálogo largo no bloquee la app. La API de selección se conserva
    para la navegación del proyecto, sin mantener una tabla oculta.
    """
    def __init__(self, parent, al_seleccionar=None, lote=8,
                 vacio_titulo="No hay resultados con estos filtros.",
                 vacio_texto="Cambia el oficio, la zona o restablece tu búsqueda.",
                 accion_vacia=None):
        super().__init__(parent, bg=color_fondo(parent))
        self.canvas = tk.Canvas(self, bg=paleta(self)['bg'], highlightthickness=0)
        self.barra = ttk.Scrollbar(self, orient='vertical', command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.barra.set)
        self.barra.pack(side='right', fill='y')
        self.canvas.pack(side='left', fill='both', expand=True)
        self.contenido = tk.Frame(self.canvas, bg=paleta(self)['bg'])
        self.ventana = self.canvas.create_window((0, 0), window=self.contenido, anchor='nw')
        self.canvas.bind('<Configure>', lambda e=None: self.canvas.itemconfigure(
            self.ventana, width=max(1, e.width-4)) if e is not None else None)
        self.contenido.bind('<Configure>', lambda e=None: self.canvas.configure(
            scrollregion=self.canvas.bbox('all')) if e is not None else None)
        self.datos, self.orden, self.tarjetas = {}, [], {}
        self.seleccion_actual = None
        self.al_seleccionar = al_seleccionar
        self.lote = lote
        self.renderizar = None
        self.mostrados = 0
        self.mas = None
        self.vacio = None
        self.vacio_titulo, self.vacio_texto = vacio_titulo, vacio_texto
        self.accion_vacia = accion_vacia
        self._scroll_pendiente = None
        self.bind('<Destroy>', lambda e=None: self._cancelar_scroll_pendiente()
                  if e is not None and e.widget is self else None)

    def cargar(self, registros, renderizar, clave=lambda r: r['id']):
        nuevos = {str(clave(r)): dict(r) for r in registros}
        if nuevos == self.datos and list(nuevos) == self.orden and self.renderizar is not None:
            return
        anterior, posicion = self.seleccion_actual, self.canvas.yview()[0]
        for hijo in self.contenido.winfo_children():
            hijo.destroy()
        self.datos = nuevos
        self.orden = list(self.datos)
        self.tarjetas, self.mostrados, self.mas = {}, 0, None
        self.renderizar = renderizar
        self.seleccion_actual = anterior if anterior in self.datos else None
        if not registros:
            card = Superficie(self.contenido, padding=24)
            card.pack(fill='x', pady=6)
            Texto(card.cuerpo, self.vacio_titulo, 14, negrita=True).pack(anchor='w')
            Texto(card.cuerpo, self.vacio_texto, 10, 'muted', wraplength=500).pack(anchor='w', pady=(8, 0))
            if self.accion_vacia:
                Boton(card.cuerpo, self.accion_vacia[0], self.accion_vacia[1], principal=True).pack(anchor='w', pady=(16, 0))
        else:
            self._mas()
            if self.seleccion_actual:
                self._asegurar(self.seleccion_actual)
                self._resaltar()
        self._cancelar_scroll_pendiente()
        def restaurar():
            self._scroll_pendiente = None
            self.canvas.yview_moveto(posicion if self.orden else 0)
        self._scroll_pendiente = self.after_idle(restaurar)

    def _cancelar_scroll_pendiente(self):
        if self._scroll_pendiente:
            self.after_cancel(self._scroll_pendiente)
            self._scroll_pendiente = None

    def _mas(self):
        if self.mas:
            self.mas.destroy()
            self.mas = None
        limite = min(len(self.orden), self.mostrados+self.lote)
        for clave in self.orden[self.mostrados:limite]:
            card = self.renderizar(self.contenido, self.datos[clave], clave)
            card.pack(fill='x', pady=(0, 10))
            self.tarjetas[clave] = card
            self._vincular(card, clave)
        self.mostrados = limite
        if limite < len(self.orden):
            self.mas = Boton(self.contenido, f'Mostrar más ({len(self.orden)-limite})', self._mas)
            self.mas.pack(fill='x', pady=(0, 12))

    def _vincular(self, widget, clave):
        if not isinstance(widget, (ttk.Button, ttk.Checkbutton, ttk.Radiobutton, ttk.Entry, tk.Text)):
            widget.bind('<Button-1>', lambda e=None, k=clave: self.selection_set(k)
                        if e is not None else None, add='+')
        for hijo in widget.winfo_children():
            self._vincular(hijo, clave)

    def _asegurar(self, clave):
        while clave not in self.tarjetas and self.mostrados < len(self.orden):
            self._mas()

    def _resaltar(self):
        for clave, card in self.tarjetas.items():
            if hasattr(card, 'seleccionar'):
                card.seleccionar(clave == self.seleccion_actual)

    def get_children(self, parent=None):
        return tuple(self.orden)

    def selection(self):
        return (self.seleccion_actual,) if self.seleccion_actual in self.datos else ()

    def selection_set(self, clave):
        if isinstance(clave, (tuple, list)):
            clave = clave[0] if clave else None
        if clave is None or str(clave) not in self.datos:
            self.seleccion_actual = None
        else:
            self.seleccion_actual = str(clave)
            self._asegurar(self.seleccion_actual)
        self._resaltar()
        if self.al_seleccionar:
            self.al_seleccionar()

    def exists(self, clave):
        return str(clave) in self.datos

    def item(self, clave, opcion=None, **kwargs):
        registro = self.datos[str(clave)]
        valores = registro.get('_values', tuple(registro.values()))
        return valores if opcion == 'values' else {'values': valores}

    def see(self, clave):
        clave = str(clave)
        if clave not in self.datos:
            return
        self._cancelar_scroll_pendiente()
        self._asegurar(clave)
        self.update_idletasks()
        alto = max(1, self.contenido.winfo_height())
        self.canvas.yview_moveto(self.tarjetas[clave].winfo_y()/alto)

    def actualizar_tema(self):
        p = paleta(self)
        self.configure(bg=p['bg'])
        self.canvas.configure(bg=p['bg'])
        self.contenido.configure(bg=p['bg'])


def vincular_scroll(ventana, lista):
    ventana.scroll_canvas = lista.canvas
    if isinstance(ventana, tk.Toplevel):
        def rueda(evento=None):
            if evento is not None and not isinstance(evento.widget, (ttk.Entry, ttk.Combobox, ttk.Spinbox, tk.Text)) and evento.delta:
                lista.canvas.yview_scroll(-1 if evento.delta > 0 else 1, 'units')
        ventana.bind('<MouseWheel>', rueda)
