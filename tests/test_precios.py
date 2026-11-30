"""Dinero, estimaciones y migraciones sin pagos o GPS reales."""
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from src.core import datos, precios


class PreciosTests(unittest.TestCase):
    def setUp(self):
        self.temporal = tempfile.TemporaryDirectory()
        self.ruta = Path(self.temporal.name)/"precios.sqlite3"
        self.parche = patch.object(datos, "DB_path", self.ruta)
        self.parche.start()

    def tearDown(self):
        self.parche.stop()
        self.temporal.cleanup()

    def crear(self, **cambios):
        campos = {"cliente":"Persona de ejemplo", "contacto":"demo@example.test",
                  "domicilio":"Casa ficticia", "descripcion":"Revisar fuga",
                  "servicio_id":"serv-plomeria", "trabajador_id":"1", "acepta_politicas":True}
        campos.update(cambios)
        return datos.guardar_solicitud(campos)

    def finalizar(self, solicitud, **campos):
        qid=datos.registrar_cotizacion(solicitud, 600, True, "Mano de obra y materiales de ejemplo", **campos)
        datos.aceptar_cotizacion(qid)
        datos.actualizar_estado(solicitud,"en_proceso")
        datos.actualizar_estado(solicitud,"completada")
        return qid

    def test_ofertas_tienen_tarifas_distintas_y_no_afirman_precios_reales(self):
        ofertas=precios.obtener_ofertas("serv-plomeria", horas=2)
        self.assertEqual({o['id'] for o in ofertas},{'1','2','41'})
        self.assertNotEqual(ofertas[0]['tarifa_hora'],ofertas[1]['tarifa_hora'])
        self.assertEqual([o['estimado'] for o in ofertas],sorted(o['estimado'] for o in ofertas))
        for oferta in ofertas:
            self.assertTrue(oferta['es_ejemplo'])
            self.assertTrue(oferta['materiales_por_confirmar'])
            self.assertEqual(oferta['materiales'],0)
            self.assertEqual(oferta['estimado'],oferta['tarifa_hora']*2+oferta['visita'])

    def test_cobro_por_servicio_tiene_alcance_y_no_multiplica_horas(self):
        corto=precios.estimar_trabajador('1','serv-plomeria',horas=1,modalidad='servicio')
        largo=precios.estimar_trabajador('1','serv-plomeria',horas=8,modalidad='servicio')
        self.assertEqual(corto['estimado'],largo['estimado'])
        self.assertEqual(corto['estimado'],corto['precio_servicio'])
        self.assertIn('alcance por acordar',corto['alcance_servicio'])

    def test_minimo_horario_se_explica_en_la_oferta(self):
        oferta=precios.estimar_trabajador('1','serv-plomeria',horas=.5)
        self.assertEqual(oferta['horas'],.5)
        self.assertEqual(oferta['horas_cobradas'],1)
        self.assertEqual(oferta['estimado'],oferta['tarifa_hora']+oferta['visita'])

    def test_horas_invalidas_no_crean_solicitudes(self):
        for horas in [True,False,0,-1,12.5,.1,1.25,'nan','inf',None,'texto']:
            with self.subTest(horas=horas), self.assertRaises(ValueError):
                self.crear(modalidad_cobro='hora',horas_estimadas=horas if horas is not None else 'no-numero')
        self.assertEqual(datos.obtener_solicitudes(),[])

    def test_modalidades_invalidas_se_rechazan(self):
        for modalidad in ['mensual','gratis','',True,{}]:
            with self.subTest(modalidad=modalidad),self.assertRaises(ValueError):
                precios.obtener_ofertas(modalidad=modalidad)

    def test_snapshot_ignora_precios_enviados_por_la_interfaz(self):
        oferta=precios.estimar_trabajador('1','serv-plomeria',horas=3)
        sid=self.crear(modalidad_cobro='hora',horas_estimadas=3,estimacion={'estimado':.01},estimado=.01,tarifa_hora=.01)
        guardada=datos.obtener_solicitud(sid)
        self.assertEqual(guardada['estado'],'pendiente')
        self.assertEqual(guardada['cotizaciones'],[])
        self.assertEqual(guardada['estimacion']['estimado'],oferta['estimado'])
        self.assertTrue(guardada['estimacion']['requiere_cotizacion'])
        self.assertEqual(datos.obtener_solicitudes()[0]['estimacion'],guardada['estimacion'])

    def test_cambiar_tarifas_no_reescribe_presupuesto_guardado(self):
        sid=self.crear(modalidad_cobro='hora',horas_estimadas=2)
        original=datos.obtener_solicitud(sid)['estimacion']
        with datos.conexion() as con:
            con.execute("UPDATE tarifas_demo SET hora_centavos=99999 WHERE trabajador_id='1'")
        self.assertNotEqual(precios.estimar_trabajador('1','serv-plomeria')['tarifa_hora'],original['tarifa_hora'])
        datos.inicializar_base()
        self.assertEqual(datos.obtener_solicitud(sid)['estimacion'],original)

    def test_una_solicitud_sin_horas_sigue_sin_estimacion_inventada(self):
        sid=self.crear()
        self.assertIsNone(datos.obtener_solicitud(sid)['estimacion'])

    def test_materiales_no_generan_comision(self):
        sid=self.crear()
        self.finalizar(sid, mano_obra=400, materiales=200)
        q=datos.obtener_solicitud(sid)['cotizaciones'][0]
        self.assertEqual(q['desglose'], {'total':600,'comision':60,'neto':540,'porcentaje':15})
        self.assertEqual(q['mano_obra'],400)
        self.assertEqual(q['materiales'],200)
        r=datos.resumen_negocio()
        self.assertEqual(r['comisiones'],60)
        self.assertEqual(r['mano_obra_finalizada'],400)
        self.assertEqual(r['materiales_reembolsados'],200)

    def test_desglose_incorrecto_no_cambia_estado(self):
        sid=self.crear()
        for valores in ({'mano_obra':400,'materiales':250},{'materiales':601},{'materiales':True}, {'mano_obra':float('nan')}):
            with self.subTest(valores=valores),self.assertRaises(ValueError):
                datos.registrar_cotizacion(sid,600,True,'Ejemplo',**valores)
        with self.assertRaises(ValueError):datos.registrar_cotizacion(sid,600,False,'Ejemplo',materiales=100)
        self.assertEqual(datos.obtener_solicitud(sid)['estado'],'pendiente')

    def test_centavos_se_conservan_incluso_con_materiales(self):
        for total,materiales in [('10.005','1.005'),('0.05','0.01'),('999999.99','123.45')]:
            r=datos.desglosar_importe(total,materiales=materiales)
            self.assertEqual(Decimal(str(r['neto']))+Decimal(str(r['comision'])),Decimal(str(r['total'])))
        for importe in (True,False,'nan','Infinity',-1):
            with self.subTest(importe=importe),self.assertRaises(ValueError):datos.desglosar_importe(importe)

    def test_pro_mantiene_materiales_fuera_de_la_comision_y_snapshot_de_plan(self):
        datos.activar_plan_pro('1')
        sid=self.crear()
        self.finalizar(sid,mano_obra=400,materiales=200)
        datos.cancelar_plan_pro('1')
        self.assertEqual(datos.obtener_solicitud(sid)['cotizaciones'][0]['desglose']['comision'],40)
        self.assertEqual(datos.resumen_negocio()['total_ofivanta'],339)

    def test_periodo_pro_anterior_conserva_precio_y_porcentaje(self):
        datos.inicializar_base()
        with datos.conexion() as con:
            con.execute("INSERT INTO suscripciones_demo VALUES (?,?,?,?,?,?,?)",('periodo-anterior','1',date.today().isoformat(),(date.today()+timedelta(days=20)).isoformat(),14900,1,7))
            con.execute('ALTER TABLE suscripciones_demo DROP COLUMN comision_porcentaje')
        datos.activar_plan_pro('1')
        self.assertEqual(datos.obtener_plan('1')['precio'],149)
        sid=self.crear()
        q=datos.registrar_cotizacion(sid,500,True,'Ejemplo de contrato anterior')
        datos.aceptar_cotizacion(q)
        self.assertEqual(datos.obtener_solicitud(sid)['cotizaciones'][0]['desglose']['porcentaje'],7)

    def test_migracion_no_altera_cotizaciones_ni_crea_estimaciones_pasadas(self):
        sid=self.crear()
        datos.registrar_cotizacion(sid,500,True,'Antes del nuevo modelo')
        with datos.conexion() as con:
            con.execute('UPDATE cotizaciones SET comision_porcentaje=10,mano_obra=NULL')
            con.execute('ALTER TABLE cotizaciones DROP COLUMN mano_obra')
            con.execute('ALTER TABLE cotizaciones DROP COLUMN materiales')
            con.execute('ALTER TABLE solicitudes DROP COLUMN estimacion_json')
        datos.inicializar_base()
        q=datos.obtener_solicitud(sid)['cotizaciones'][0]
        self.assertEqual(q['desglose']['comision'],50)
        self.assertEqual(q['materiales'],0)
        self.assertIsNone(datos.obtener_solicitud(sid)['estimacion'])

    def test_comparacion_y_equilibrio_usan_mano_de_obra(self):
        r=datos.comparar_planes(700,10,materiales=200)
        self.assertEqual(r['mano_obra'],5000)
        self.assertEqual(r['materiales'],2000)
        self.assertEqual(r['comision_basica'],750)
        self.assertEqual(r['comision_pro'],500)
        self.assertEqual(r['diferencia'],-49)
        self.assertEqual(r['punto_equilibrio_mano_obra'],5980)
        sin_labor=datos.comparar_planes(200,10,materiales=200)
        self.assertEqual(sin_labor['diferencia'],-299)


if __name__=='__main__':unittest.main()
