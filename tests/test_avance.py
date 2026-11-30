"""La demostración guarda etapas coherentes y elimina sus datos personales."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.core import avance, datos, perfiles


class AvanceTests(unittest.TestCase):
    def setUp(self):
        self.temporal = tempfile.TemporaryDirectory()
        self.ruta = Path(self.temporal.name) / 'avance.sqlite3'
        self.parche = patch.object(datos, 'DB_path', self.ruta)
        self.parche.start()

    def tearDown(self):
        self.parche.stop()
        self.temporal.cleanup()

    def crear(self, db_path=None):
        return datos.guardar_solicitud('Cliente de prueba', 'demo@example.test',
            'Domicilio ficticio', 'Revisar una fuga', 'serv-plomeria', '1',
            acepta_politicas=True, db_path=db_path)

    def confirmar(self, db_path=None):
        sid = self.crear(db_path)
        qid = datos.registrar_cotizacion(sid, 500, True, 'Revisión de ejemplo', db_path=db_path)
        datos.aceptar_cotizacion(qid, db_path=db_path)
        return sid

    def test_recorrido_guarda_etapas_y_estado_del_trabajo_juntos(self):
        sid = self.confirmar()
        self.assertEqual(avance.obtener(sid)['etapa'], 'confirmado')
        eventos_iniciales = len(datos.obtener_solicitud(sid)['movimientos'])
        for etapa, estado in [('en_camino', 'cotizacion_aceptada'),
                              ('llego', 'cotizacion_aceptada'),
                              ('en_trabajo', 'en_proceso'), ('finalizado', 'completada')]:
            with self.subTest(etapa=etapa):
                resultado = avance.avanzar(sid)
                self.assertEqual(resultado['etapa'], etapa)
                self.assertTrue(resultado['es_demo'])
                self.assertEqual(datos.obtener_solicitud(sid)['estado'], estado)
                avance.preparar()
                self.assertEqual(avance.obtener(sid), resultado)
        solicitud = datos.obtener_solicitud(sid)
        self.assertEqual(len(solicitud['movimientos']), eventos_iniciales + 4)
        self.assertEqual([m['detalle'] for m in solicitud['movimientos'][-4:]],
            ['Demostración: ' + avance.TITULOS[e] for e in avance.ETAPAS[1:]])
        self.assertEqual(solicitud['movimientos'][-1]['fecha'], resultado['actualizada_en'])
        with self.assertRaises(ValueError):
            avance.avanzar(sid)

    def test_solicitud_sin_cotizacion_aceptada_no_avanza(self):
        sid = self.crear()
        for etapa in ('pendiente', 'cotizada'):
            with self.subTest(etapa=etapa):
                self.assertEqual(avance.obtener(sid)['etapa'], etapa)
                antes = datos.obtener_solicitud(sid)
                with self.assertRaises(ValueError):
                    avance.avanzar(sid)
                self.assertEqual(datos.obtener_solicitud(sid), antes)
            if etapa == 'pendiente':
                datos.registrar_cotizacion(sid, 500, True, 'Revisión de ejemplo')
        with datos.conexion() as con:
            self.assertEqual(con.execute('SELECT COUNT(*) FROM avance_demostracion').fetchone()[0], 0)

    def test_cancelacion_prevalece_sobre_etapa_de_demostracion(self):
        sid = self.confirmar()
        avance.avanzar(sid)
        datos.cancelar_solicitud(sid)
        solicitud = datos.obtener_solicitud(sid)
        estado = avance.obtener(sid)
        self.assertEqual(estado['etapa'], 'cancelada')
        self.assertEqual(estado['actualizada_en'], solicitud['movimientos'][-1]['fecha'])
        with self.assertRaises(ValueError):
            avance.avanzar(sid)
        self.assertEqual(datos.obtener_solicitud(sid), solicitud)

    def test_estado_cambiado_desde_otra_pantalla_se_refleja(self):
        sid = self.confirmar()
        avance.avanzar(sid)
        datos.actualizar_estado(sid, 'en_proceso')
        solicitud = datos.obtener_solicitud(sid)
        estado = avance.obtener(sid)
        self.assertEqual(estado['etapa'], 'en_trabajo')
        self.assertEqual(estado['actualizada_en'], solicitud['movimientos'][-1]['fecha'])
        self.assertEqual(avance.avanzar(sid)['etapa'], 'finalizado')

    def test_fallo_de_historial_revierte_etapa_y_estado(self):
        sid = self.confirmar()
        avance.avanzar(sid)
        avance.avanzar(sid)
        solicitud = datos.obtener_solicitud(sid)
        anterior = avance.obtener(sid)
        with datos.conexion() as con:
            con.execute('''CREATE TRIGGER fallo_historial BEFORE INSERT ON movimientos
                WHEN NEW.detalle LIKE 'Demostración:%'
                BEGIN SELECT RAISE(ABORT, 'Fallo simulado de escritura'); END''')
        with self.assertRaises(sqlite3.IntegrityError):
            avance.avanzar(sid)
        self.assertEqual(datos.obtener_solicitud(sid), solicitud)
        self.assertEqual(avance.obtener(sid), anterior)

    def test_identificadores_invalidos_tienen_error_claro(self):
        for sid in (None, [], True, 1, '', ' ', 'inexistente'):
            for funcion in (avance.obtener, avance.avanzar):
                with self.subTest(solicitud=sid, funcion=funcion.__name__), self.assertRaises(ValueError):
                    funcion(sid)

    def test_exportar_sin_tabla_de_avance_es_compatible(self):
        sid = self.crear()
        exportacion = perfiles.exportar_datos()
        self.assertEqual(exportacion['avance_demostracion'], [])
        self.assertEqual(exportacion['solicitudes'][0]['id'], sid)
        with datos.conexion() as con:
            self.assertIsNone(con.execute("SELECT 1 FROM sqlite_master WHERE name='avance_demostracion'").fetchone())
        perfiles.borrar_datos('BORRAR')
        self.assertEqual(datos.obtener_solicitudes(), [])

    def test_exportar_incluye_avance_local_y_fecha(self):
        sid = self.confirmar()
        resultado = avance.avanzar(sid)
        exportacion = perfiles.exportar_datos()
        self.assertEqual(exportacion['avance_demostracion'],
            [{'solicitud_id': sid, 'etapa': 'en_camino', 'actualizada_en': resultado['actualizada_en']}])

    def test_borrar_limpia_avance_antes_de_solicitudes_y_respeta_otra_cuenta(self):
        sid = self.confirmar()
        avance.avanzar(sid)
        otra_ruta = Path(self.temporal.name) / 'otra_cuenta.sqlite3'
        otro_sid = self.confirmar(otra_ruta)
        avance.avanzar(otro_sid, db_path=otra_ruta)
        with self.assertRaises(ValueError):
            perfiles.borrar_datos('borrar')
        self.assertEqual(avance.obtener(sid)['etapa'], 'en_camino')
        perfiles.borrar_datos('BORRAR')
        exportacion = perfiles.exportar_datos()
        for tabla in ('avance_demostracion', 'solicitudes', 'cotizaciones', 'movimientos', 'aceptaciones'):
            self.assertEqual(exportacion[tabla], [])
        self.assertEqual(len(datos.obtener_trabajadores()), len(datos.TRABAJADORES))
        self.assertEqual(avance.obtener(otro_sid, db_path=otra_ruta)['etapa'], 'en_camino')
        self.assertEqual(len(datos.obtener_solicitudes(db_path=otra_ruta)), 1)


if __name__ == '__main__':
    unittest.main()
