import tkinter as tk
import unittest
from src.app.carga import ActualizacionPendiente
from src.app.tarjetas import ListaTarjetas
from src.app.diseno import Superficie


class CargaTests(unittest.TestCase):
    def setUp(self):
        self.root=tk.Tk(); self.root.withdraw()
    def tearDown(self):
        self.root.destroy()
    def test_escritura_rapida_solo_ejecuta_la_ultima_busqueda(self):
        llamadas=[]
        carga=ActualizacionPendiente(self.root,lambda:llamadas.append('hecho'),demora=0)
        for _ in range(30):carga.solicitar()
        self.root.update()
        self.assertEqual(llamadas,['hecho'])
    def test_destruir_panel_cancela_su_busqueda(self):
        panel=tk.Frame(self.root); llamadas=[]
        carga=ActualizacionPendiente(panel,lambda:llamadas.append('error'),demora=0)
        carga.solicitar(); panel.destroy(); self.root.update()
        self.assertEqual(llamadas,[])
    def test_datos_sin_cambios_conservan_tarjeta_y_seleccion(self):
        lista=ListaTarjetas(self.root)
        filas=[{'id':'1','nombre':'Ejemplo'}]
        render=lambda parent,*args:Superficie(parent)
        lista.cargar(filas,render); lista.selection_set('1')
        original=lista.tarjetas['1']
        lista.cargar([dict(filas[0])],render)
        self.assertIs(lista.tarjetas['1'],original)
        filas[0]['nombre']='Actualizado';lista.cargar(filas,render)
        self.assertIsNot(lista.tarjetas['1'],original)
        self.assertEqual(lista.selection(),('1',))
