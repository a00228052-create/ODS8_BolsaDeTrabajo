import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from src.core import datos
from src.core.catalogo import SERVICIOS, TRABAJADORES


class CatalogoAmpliadoTests(unittest.TestCase):
    def test_identificadores_y_nombres_de_oficios_son_unicos(self):
        self.assertEqual(len({s[0] for s in SERVICIOS}), len(SERVICIOS))
        self.assertEqual(len({s[1] for s in SERVICIOS}), len(SERVICIOS))
        self.assertTrue(all(s[0].startswith("serv-") and s[1] and s[2] for s in SERVICIOS))

    def test_perfiles_referencian_oficios_existentes(self):
        servicios = {s[0] for s in SERVICIOS}
        self.assertEqual(len({t[0] for t in TRABAJADORES}), len(TRABAJADORES))
        self.assertEqual({t[5] for t in TRABAJADORES}, servicios)
        for trabajador in TRABAJADORES:
            with self.subTest(trabajador=trabajador[0]):
                self.assertEqual(len(trabajador), 6)
                self.assertTrue(trabajador[1] and trabajador[2] and trabajador[3])
                self.assertIs(type(trabajador[4]), bool)

    def test_conserva_los_identificadores_originales(self):
        self.assertTrue({"serv-plomeria", "serv-electricidad", "serv-limpieza",
                         "serv-reparaciones", "serv-pintura", "serv-carpinteria",
                         "serv-jardineria", "serv-cerrajeria"}.issubset({s[0] for s in SERVICIOS}))
        originales = {t[0]: t for t in TRABAJADORES if t[0] in {str(i) for i in range(1, 11)}}
        self.assertEqual(len(originales), 10)
        self.assertEqual(originales["1"][1], "Ana López")
        self.assertEqual(originales["1"][5], "serv-plomeria")
        self.assertFalse(originales["4"][4])

    def test_cada_oficio_ofrece_al_menos_tres_opciones_de_perfil(self):
        conteo = Counter(t[5] for t in TRABAJADORES)
        for servicio_id, nombre, _ in SERVICIOS:
            with self.subTest(oficio=nombre):
                self.assertGreaterEqual(conteo[servicio_id], 3)
                self.assertGreaterEqual(sum(t[4] for t in TRABAJADORES if t[5] == servicio_id), 2)

    def test_migracion_amplia_catalogo_sin_reemplazar_perfiles_ni_solicitudes(self):
        from src.core.catalogo import TRABAJADORES as actuales
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta)/'catalogo_anterior.sqlite3'
            with patch.object(datos, 'TRABAJADORES', actuales[:40]):
                datos.inicializar_base(ruta)
                sid = datos.guardar_solicitud('Cliente anterior', 'demo@example.test',
                    'Casa de ejemplo', 'Revisión anterior', 'serv-plomeria', '1',
                    db_path=ruta, acepta_politicas=True)
                qid = datos.registrar_cotizacion(sid, 500, True, 'Cotización anterior', db_path=ruta)
                datos.aceptar_cotizacion(qid, db_path=ruta)
                solicitud_anterior = datos.obtener_solicitud(sid, db_path=ruta)
            with datos.conexion(ruta) as con:
                con.execute("UPDATE trabajadores SET descripcion='Descripción personalizada existente' WHERE id='1'")
            datos.inicializar_base(ruta)
            trabajadores = datos.obtener_trabajadores(db_path=ruta)
            self.assertEqual(len(trabajadores), len(actuales))
            self.assertEqual(next(t['descripcion'] for t in trabajadores if t['id']=='1'), 'Descripción personalizada existente')
            self.assertEqual(datos.obtener_solicitud(sid, db_path=ruta), solicitud_anterior)

    def test_carga_nuevos_oficios_y_perfiles_sin_duplicarlos(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "catalogo.sqlite3"
            datos.inicializar_base(ruta)
            datos.inicializar_base(ruta)
            self.assertEqual(len(datos.obtener_servicios(ruta)), len(SERVICIOS))
            self.assertEqual(len(datos.obtener_trabajadores(db_path=ruta)), len(TRABAJADORES))
            for oficio in ("serv-internet", "serv-paneles-solares", "serv-fumigacion"):
                trabajadores = datos.obtener_trabajadores(oficio, db_path=ruta)
                self.assertTrue(trabajadores)
                self.assertTrue(all(t["servicio_id"] == oficio for t in trabajadores))


if __name__ == "__main__":
    unittest.main()
