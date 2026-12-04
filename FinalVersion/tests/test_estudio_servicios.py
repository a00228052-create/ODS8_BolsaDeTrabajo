"""Recorrido de seguimiento y precios desde las pantallas de la app."""
import struct
import tempfile
import tkinter as tk
import unittest
import zlib
from pathlib import Path
from tkinter import ttk
from unittest.mock import patch
from src.app.main import main
from src.app.seguimiento_cliente import abrir_cotizacion
from src.core import datos, mapa


def hijos(parent, clase):
    for w in parent.winfo_children():
        if isinstance(w, clase): yield w
        yield from hijos(w, clase)


def boton(parent, texto):
    return next(w for w in hijos(parent, ttk.Button) if w.cget('text')==texto)


class EstudioServiciosTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.parche=patch.object(datos,'DB_path',Path(self.tmp.name)/'servicios.sqlite3')
        self.parche.start()
        self.root=tk.Tk(); self.root.withdraw()
        self.errores=[]
        self.root.report_callback_exception=lambda tipo,e,t:self.errores.append(str(e))
        with patch('src.app.main.tk.Tk',return_value=self.root),patch.object(self.root,'mainloop'):
            main(requerir_sesion=False)

    def tearDown(self):
        self.root.update(); self.root.destroy()
        self.parche.stop(); self.tmp.cleanup()
        self.assertEqual(self.errores,[])

    def solicitud(self):
        return datos.guardar_solicitud('Persona de ejemplo','demo@example.test','Lugar ficticio',
            'Revisión de una fuga','serv-plomeria','1',acepta_politicas=True)

    def test_inicio_abre_el_avance_de_su_solicitud_activa(self):
        activa=self.solicitud()
        terminada=self.solicitud()
        q=datos.registrar_cotizacion(terminada,500,False,'Revisión de ejemplo')
        datos.aceptar_cotizacion(q)
        datos.actualizar_estado(terminada,'en_proceso'); datos.actualizar_estado(terminada,'completada')
        self.root.inicio.actualizar()
        boton(self.root.inicio.cliente,'Ver avance').invoke()
        vista=self.root.navegador.actual
        self.assertEqual(vista.mapa.solicitud()['id'],activa)
        vista.seleccionar_solicitud(terminada)
        self.root.botones_menu['Inicio'].invoke()
        boton(self.root.inicio.cliente,'Ver avance').invoke()
        self.assertIs(self.root.navegador.actual,vista)
        self.assertEqual(vista.mapa.solicitud()['id'],activa)

    def test_inicio_rechaza_horas_fuera_de_intervalo_sin_abrir_catalogo(self):
        inicio=self.root.inicio.cliente
        inicio.horas.set('0.75')
        inicio.solicitar_rapido()
        self.assertEqual(self.root.navegador.actual.titulo,'Inicio')
        self.assertFalse(getattr(self.root,'_solicitud_rapida',None))
        inicio.horas.set('2,5')
        inicio.solicitar_rapido()
        self.assertEqual(self.root.navegador.actual.titulo,'Buscar servicio')
        self.assertEqual(self.root._solicitud_rapida['horas_estimadas'],2.5)

    def test_cotizacion_antigua_separa_materiales_sin_perder_porcentaje(self):
        sid=self.solicitud()
        datos.activar_plan_pro('1')
        with datos.conexion() as con:
            con.execute('UPDATE solicitudes SET estimacion_json=NULL WHERE id=?',(sid,))
            con.execute('UPDATE suscripciones_demo SET comision_porcentaje=7 WHERE trabajador_id=?',('1',))
        vista=abrir_cotizacion(self.root,sid)
        for entrada,valor in zip(hijos(vista,ttk.Entry),('500','100')):
            entrada.delete(0,'end'); entrada.insert(0,valor)
        next(hijos(vista,ttk.Checkbutton)).invoke()
        next(hijos(vista,tk.Text)).insert('1.0','Incluye revisión y material de ejemplo.')
        textos=[w.cget('text') for w in hijos(vista,tk.Label)]
        self.assertTrue(any('$35' in t for t in textos),textos)
        boton(vista,'Guardar cotización').invoke()
        q=datos.obtener_solicitud(sid)['cotizaciones'][0]
        self.assertEqual(q['importe'],600)
        self.assertEqual(q['materiales'],100)
        self.assertEqual(q['desglose']['comision'],35)

    def test_esquinas_del_boton_toman_el_fondo_de_su_panel(self):
        from src.app.diseno import paleta
        for oscuro in (True,False):
            self.root.establecer_tema(oscuro,persistir=False)
            panel=ttk.Frame(self.root)
            btn=ttk.Button(panel,text='Una acción')
            self.root._adaptar_boton(btn)
            self.assertEqual(ttk.Style(self.root).lookup(btn.cget('style'),'background'),paleta(self.root)['bg'])
            panel.destroy()

    def test_textos_del_sistema_son_legibles_en_ambos_temas(self):
        from src.app.diseno import paleta
        texto=tk.Text(self.root)
        lista=tk.Listbox(self.root)
        for oscuro in (True,False,True):
            self.root.establecer_tema(oscuro,persistir=False)
            for control in (texto,lista):
                self.assertEqual(control.cget('background'),paleta(self.root)['surface'])
                self.assertEqual(control.cget('foreground'),paleta(self.root)['text'])

    def test_mapa_nocturno_sigue_siendo_una_imagen_png_valida(self):
        def chunk(tipo,contenido):
            return struct.pack('>I',len(contenido))+tipo+contenido+struct.pack('>I',zlib.crc32(tipo+contenido)&0xffffffff)
        original=(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',256,256,8,3,0,0,0))+
                  chunk(b'PLTE',b'\xff\xff\xff\x00\x00\xff')+chunk(b'IDAT',zlib.compress(b'\0'*257*256))+chunk(b'IEND',b''))
        nocturno=mapa.estilo_nocturno(original)
        imagen=tk.PhotoImage(master=self.root,data=nocturno)
        self.assertEqual((imagen.width(),imagen.height()),(256,256))
        self.assertNotEqual(imagen.get(0,0),(255,255,255))
        self.assertEqual(mapa.validar_png(nocturno),nocturno)


if __name__=='__main__':unittest.main()
