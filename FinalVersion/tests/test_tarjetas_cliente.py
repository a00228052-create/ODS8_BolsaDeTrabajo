"""Recorrido nativo: comparar, conservar la elección y revisar antes de contratar."""
import tempfile
import re
import tkinter as tk
import unittest
from datetime import date
from pathlib import Path
from tkinter import ttk
from unittest.mock import patch

from src.app.diseno import Texto
from src.app.tarjetas import ListaTarjetas, TarjetaSeleccionable
from src.app.ui import Navegador
from src.app.win_form import open_win_form
from src.app.win_list import abrir_perfil, open_win_list
from src.app.win_table import abrir_detalles, open_win_table
from src.core import datos, precios


def widgets(parent, clase):
    encontrados = []
    for hijo in parent.winfo_children():
        if isinstance(hijo, clase):
            encontrados.append(hijo)
        encontrados.extend(widgets(hijo, clase))
    return encontrados


def boton(parent, texto):
    return next(w for w in widgets(parent, ttk.Button) if w.cget("text") == texto)


class TarjetasClienteTests(unittest.TestCase):
    def setUp(self):
        self.temporal = tempfile.TemporaryDirectory()
        self.parche = patch.object(datos, "DB_path", Path(self.temporal.name) / "cliente.sqlite3")
        self.parche.start()
        self.root = tk.Tk()
        self.root.withdraw()
        self.root._modo_oscuro = True
        self.errores = []
        self.root.report_callback_exception = lambda tipo, error, traza: self.errores.append(str(error))

    def tearDown(self):
        self.root.update()
        self.root.destroy()
        self.parche.stop()
        self.temporal.cleanup()
        self.assertEqual(self.errores, [])

    def servicio(self):
        return next(s for s in datos.obtener_servicios() if s["id"] == "serv-plomeria")

    def navegar_dentro(self):
        contenedor = ttk.Frame(self.root)
        contenedor.pack(fill="both", expand=True)
        self.root.navegador = Navegador(contenedor)

    def test_carga_por_lotes_y_seleccion_del_ultimo_resultado(self):
        lista = ListaTarjetas(self.root, lote=8)
        lista.pack(fill="both", expand=True)
        def dibujar(parent, registro, clave):
            card = TarjetaSeleccionable(parent)
            Texto(card.cuerpo, registro["nombre"]).pack()
            return card
        filas = [{"id": str(n), "nombre": f"Profesional de ejemplo {n}"} for n in range(20)]
        lista.cargar(filas, dibujar)
        self.assertEqual(len(lista.get_children()), 20)
        self.assertEqual(len(lista.tarjetas), 8)
        lista.selection_set("19")
        lista.see("19")
        self.assertEqual(lista.selection(), ("19",))
        self.assertTrue(lista.tarjetas["19"].seleccionada)
        lista.cargar(filas[:2], dibujar)
        self.assertEqual(lista.selection(), ())
        self.assertEqual(widgets(self.root, ttk.Treeview), [])

    def test_callbacks_sin_evento_no_cambian_la_seleccion_ni_fallan(self):
        lista = ListaTarjetas(self.root)
        lista.pack(fill="both", expand=True)
        lista.cargar([{"id": "1"}], lambda parent, fila, clave: TarjetaSeleccionable(parent))
        for widget, evento in ((lista.canvas, "<Configure>"), (lista.contenido, "<Configure>"),
                               (lista, "<Destroy>"), (lista.tarjetas["1"], "<Button-1>")):
            comando = re.search(r"\[([^\s\]]+)", widget.bind(evento)).group(1)
            widget.tk.call(comando)
        self.assertEqual(lista.selection(), ())
        self.assertTrue(lista.winfo_exists())
        self.assertEqual(self.errores, [])

    def test_catalogo_aplica_preferencia_inicial_y_al_volver(self):
        self.root._preferencia_busqueda = {"horas": 3.5, "modalidad": "servicio"}
        win = open_win_list(self.root, "serv-plomeria")
        self.assertEqual(win.modalidad_cobro.get(), "servicio")
        self.assertEqual(float(win.horas_estimadas.get()), 3.5)
        self.assertIsNone(self.root._preferencia_busqueda)
        self.assertTrue(all(t["modalidad"] == "servicio" for t in win.tabla.datos.values()))
        self.root._preferencia_busqueda = {"horas": .5, "modalidad": "hora"}
        win.seleccionar_categoria("serv-electricidad")
        self.assertTrue(all(t["horas"] == .5 and t["horas_cobradas"] == 1
                            for t in win.tabla.datos.values()))
        self.assertIsNone(self.root._preferencia_busqueda)
        self.assertEqual(widgets(win, ttk.Treeview), [])

    def test_pedir_recalcula_duracion_escrita_y_bloquea_una_invalida(self):
        win = open_win_list(self.root, "serv-plomeria")
        win.tabla.selection_set("1|serv-plomeria")
        win.horas_estimadas.set("5.5")
        with patch("src.app.win_list.open_win_form") as form:
            boton(win, "Solicitar servicio").invoke()
            self.assertEqual(form.call_args.kwargs["trabajador"]["horas"], 5.5)
            self.assertEqual(form.call_args.kwargs["trabajador"]["modalidad"], "hora")
            form.reset_mock()
            win.horas_estimadas.set("nan")
            boton(win, "Solicitar servicio").invoke()
            form.assert_not_called()

    def test_perfil_conserva_el_precio_por_servicio_y_la_duracion(self):
        win = abrir_perfil(self.root, "1", "serv-plomeria", horas=4.5, modalidad="servicio")
        with patch("src.app.win_list.open_win_form") as form:
            boton(win, "Solicitar servicio").invoke()
        self.assertEqual(form.call_args.args[2]["modalidad"], "servicio")
        self.assertEqual(form.call_args.args[2]["horas"], 4.5)
        self.assertEqual(widgets(win, ttk.Treeview), [])

    def test_abrir_perfil_desde_catalogo_conserva_el_modo_editado(self):
        win = open_win_list(self.root, "serv-plomeria")
        win.tabla.selection_set("1|serv-plomeria")
        win.modalidad_cobro.set("servicio")
        win.horas_estimadas.set("4.5")
        with patch("src.app.win_list.abrir_perfil") as perfil:
            boton(win, "Ver perfil y opiniones").invoke()
        self.assertEqual(perfil.call_args.kwargs, {"horas": 4.5, "modalidad": "servicio"})

    def test_ver_favoritos_ignora_filtros_anteriores_de_otro_oficio(self):
        datos.alternar_favorito("1")
        win = open_win_list(self.root, "serv-electricidad")
        win.buscar("electricidad")
        win.ver_favoritos()
        self.assertIn("1|serv-plomeria", win.tabla.get_children())
        self.assertTrue(all(t["favorito"] for t in win.tabla.datos.values()))

    def test_inicio_rapido_pasa_preferencias_sin_reescribir_el_borrador(self):
        self.navegar_dentro()
        self.root._solicitud_rapida = {
            "servicio_id": "serv-plomeria", "domicilio": "Casa ficticia en León",
            "fecha": date.today().isoformat(), "horario": "Por acordar", "urgencia": "Normal",
            "modalidad_cobro": "servicio", "horas_estimadas": 4.5,
        }
        oferta = precios.estimar_trabajador("1", "serv-plomeria")
        form = open_win_form(self.root, self.servicio(), oferta)
        self.assertEqual(form.domicilio.get(), "Casa ficticia en León")
        self.assertEqual(form.modalidad_cobro.get(), "servicio")
        self.assertEqual(float(form.horas_estimadas.get()), 4.5)
        self.assertFalse(form.acepta_politicas.get())
        self.assertFalse(form.mayor_edad.get())
        self.assertIsNone(self.root._solicitud_rapida)
        form.nombre.set("Mi borrador")
        form.horas_estimadas.set("3")
        repetido = open_win_form(self.root, self.servicio(), oferta)
        self.assertIs(repetido, form)
        self.assertEqual(repetido.nombre.get(), "Mi borrador")
        self.assertEqual(repetido.horas_estimadas.get(), "3")

    def test_confirmacion_recalcula_y_guarda_estimado_sin_crear_cobro(self):
        oferta = precios.estimar_trabajador("1", "serv-plomeria")
        form = open_win_form(self.root, self.servicio(), oferta)
        form.nombre.set("Cliente de prueba")
        form.contacto.set("demo@example.test")
        form.domicilio.set("Lugar ficticio para prueba")
        form.descripcion.insert("1.0", "Revisar una fuga debajo del lavabo")
        form.acepta_politicas.set(True)
        form.mayor_edad.set(True)
        form.horas_estimadas.set("0.5")
        esperado = precios.estimar_trabajador("1", "serv-plomeria", horas=.5)
        with patch("src.app.win_form.messagebox.askyesno", return_value=True) as confirmar, \
                patch("src.app.win_form.messagebox.showinfo"):
            form.validar_y_confirmar()
        self.assertIn(f"${esperado['estimado']:,.2f}", confirmar.call_args.args[1])
        solicitud = datos.obtener_solicitudes()[0]
        self.assertEqual(solicitud["estado"], "pendiente")
        self.assertIsNone(solicitud["importe"])
        self.assertEqual(solicitud["estimacion"]["horas"], .5)
        self.assertEqual(solicitud["estimacion"]["horas_cobradas"], 1)
        self.assertEqual(solicitud["estimacion"]["estimado"], esperado["estimado"])
        self.assertEqual(datos.obtener_solicitud(solicitud["id"])["cotizaciones"], [])
        detalle = abrir_detalles(self.root, solicitud["id"])
        textos = "\n".join(w.get("1.0", "end") for w in widgets(detalle, tk.Text))
        self.assertIn(f"Estimado inicial: ${esperado['estimado']:,.2f}", textos)

    def test_historial_y_cotizaciones_funcionan_sin_tablas(self):
        sid = datos.guardar_solicitud("Cliente de prueba", "demo@example.test", "Casa ficticia",
            "Revisión de fuga de agua", "serv-plomeria", "1", acepta_politicas=True)
        qid = datos.registrar_cotizacion(sid, 500, True, "Incluye reparación y materiales", materiales=200)
        # Las cotizaciones previas a la nueva versión no tenían este campo.
        with datos.conexion() as con:
            con.execute("UPDATE cotizaciones SET mano_obra=NULL WHERE id=?", (qid,))
        historial = open_win_table(self.root)
        historial.tabla.selection_set(sid)
        detalle = abrir_detalles(self.root, sid)
        detalle.cotizaciones.selection_set(qid)
        with patch("src.app.win_table.messagebox.askyesno", return_value=True):
            boton(detalle, "Aceptar cotización").invoke()
        historial.actualizar()
        self.assertEqual(historial.tabla.item(sid, "values")[-1], "Confirmada")
        self.assertEqual(datos.obtener_solicitud(sid)["estado"], "cotizacion_aceptada")
        self.assertEqual(widgets(historial, ttk.Treeview), [])
        self.assertEqual(widgets(detalle, ttk.Treeview), [])


if __name__ == "__main__":
    unittest.main()
