"""Agrupa cambios rápidos para no reconstruir la pantalla por cada tecla."""
class ActualizacionPendiente:
    def __init__(self, widget, funcion, demora=180):
        self.widget, self.funcion, self.demora = widget, funcion, demora
        self.evento = None
        widget.bind('<Destroy>', self._cerrar, add='+')

    def cancelar(self):
        if self.evento is not None:
            self.widget.after_cancel(self.evento)
            self.evento = None

    def solicitar(self, *args):
        self.cancelar()
        self.evento = self.widget.after(self.demora, self.ejecutar)

    def ejecutar(self):
        self.cancelar()
        if self.widget.winfo_exists():
            return self.funcion()

    def _cerrar(self, evento=None):
        if evento is not None and evento.widget is self.widget:
            self.cancelar()
