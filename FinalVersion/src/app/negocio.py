"""Planes del profesional y simulación de ingresos, sin tablas de administración."""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser

from ..core import datos
from .diseno import Boton, Icono, Rejilla, Superficie, Texto, marco, paleta
from .ui import aviso_error, dinero, fecha_corta, notificar_cambio


def _decimal(valor, nombre, maximo=1_000_000):
    if isinstance(valor, bool):
        raise ValueError(f"Revisa {nombre}.")
    try:
        resultado = Decimal(str(valor))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"Revisa {nombre}.") from None
    if not resultado.is_finite() or not 0 <= resultado <= maximo:
        raise ValueError(f"Revisa {nombre}: usa un número entre 0 y {maximo:,}.")
    return resultado


def _redondear(valor):
    return valor.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def escenario_operativo(labor, materiales, cantidad, extra=15, cac=40,
                       repeticiones=4, dispersiones=4, usar_connect=True):
    """Hipótesis de contribución antes de gastos fijos e ISR; nunca crea cobros.

    Supone tarifas de plataforma brutas con IVA16% incluido cuando corresponde.
    Compara ingresos sin IVA con gastos sin IVA, suponiendo acreditamiento válido.
    Para pagos nacionales usa la tarifa pública consultada de Stripe Payments;
    Connect es un escenario opcional con cuatro dispersiones por periodo.
    """
    labor = _decimal(labor, "la mano de obra")
    materiales = _decimal(materiales, "los materiales")
    n = _decimal(cantidad, "la cantidad", 10000)
    if n != int(n):
        raise ValueError("La cantidad de trabajos debe ser entera.")
    extra = _decimal(extra, "el costo operativo")
    cac = _decimal(cac, "la adquisición de clientes")
    repeticiones = _decimal(repeticiones, "los trabajos por cliente", 10000)
    dispersiones = _decimal(dispersiones, "las dispersiones", 100)
    if type(usar_connect) is not bool:
        raise ValueError("Indica si deseas incluir los costos de Connect.")
    if repeticiones < 1 or dispersiones < 1 or dispersiones != int(dispersiones):
        raise ValueError("Usa al menos un trabajo por cliente y una dispersión entera.")
    iva = Decimal("1.16")
    pago_unitario = _redondear((labor + materiales)*Decimal("0.036") + 3)
    resultado = {}
    for clave, tasa, cuota in (("basico", datos.COMISION_PORCENTAJE, Decimal(0)),
                              ("pro", datos.COMISION_PRO_PORCENTAJE, Decimal(datos.PRECIO_PRO_CENTAVOS)/100)):
        comision = _redondear(labor*Decimal(tasa)/100)
        ingreso_bruto = comision*n + cuota
        ingreso_sin_iva = ingreso_bruto/iva
        procesamiento = pago_unitario*n
        if cuota:
            procesamiento += _redondear(cuota*Decimal("0.036") + 3)
        monto_profesional = (labor + materiales - comision)*n
        pagos = min(dispersiones, n)
        connect = (Decimal(35) + pagos*12 + monto_profesional*Decimal("0.0025")) if usar_connect and n else Decimal(0)
        operativo = extra*n
        adquisicion = cac*n/repeticiones
        contribucion = ingreso_sin_iva - procesamiento - connect - operativo - adquisicion
        resultado[clave] = {"ingreso_bruto":float(_redondear(ingreso_bruto)),
                           "ingreso_sin_iva":float(_redondear(ingreso_sin_iva)),
                           "procesamiento":float(_redondear(procesamiento)),
                           "salida_procesamiento_con_iva":float(_redondear(procesamiento*iva)),
                           "connect":float(_redondear(connect)),
                           "operativo":float(_redondear(operativo)),
                           "adquisicion":float(_redondear(adquisicion)),
                           "contribucion":float(_redondear(contribucion)),
                           "por_trabajo":float(_redondear(contribucion/n)) if n else None}
    return resultado


class AgendaTarjetas:
    """Selección de solicitudes representadas con tarjetas, no con una rejilla."""
    def __init__(self, parent):
        self.parent = parent
        self.ids, self.tarjetas, self.elegida = [], {}, ()

    def get_children(self, item=None):
        return tuple(self.ids)

    def selection(self):
        return self.elegida

    def selection_set(self, identificador):
        if identificador in self.ids:
            self.elegida = (identificador,)

    def see(self, identificador):
        if identificador in self.tarjetas:
            self.tarjetas[identificador].focus_set()

    def cargar(self, solicitudes):
        for hijo in self.parent.winfo_children():
            hijo.destroy()
        self.ids, self.tarjetas, self.elegida = [], {}, ()
        for s in solicitudes:
            card = Superficie(self.parent, padding=14)
            card.pack(fill="x", pady=(0, 8))
            body = card.cuerpo
            def abrir(identificador=s["id"]):
                from .win_table import abrir_detalles
                self.selection_set(identificador)
                abrir_detalles(self.parent, identificador)
            Boton(body, "Ver solicitud", abrir).pack(side="right", padx=(12, 0))
            Texto(body, s["servicio"]+" · "+s["estado_texto"], 11, negrita=True).pack(anchor="w")
            Texto(body, fecha_corta(s["fecha"])+" · "+s["horario"], 9, "muted").pack(anchor="w", pady=(4, 0))
            self.ids.append(s["id"])
            self.tarjetas[s["id"]] = card


class Negocio(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=paleta(parent)["bg"])
        self._color_fondo = "bg"
        self.scroll_canvas = tk.Canvas(self, bg=paleta(self)["bg"], highlightthickness=0)
        self.scroll_canvas._color_fondo = "bg"
        barra = ttk.Scrollbar(self, orient="vertical", command=self.scroll_canvas.yview)
        self.scroll_canvas.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        self.scroll_canvas.pack(side="left", fill="both", expand=True)
        self.body = marco(self.scroll_canvas, padx=24, pady=20)
        self.body._scroll_canvas = self.scroll_canvas
        self._scroll_target = self.scroll_canvas
        self.body._scroll_target = self.scroll_canvas
        ventana = self.scroll_canvas.create_window(0, 0, window=self.body, anchor="nw")
        self.body.bind("<Configure>", lambda e: self.scroll_canvas.configure(scrollregion=self.scroll_canvas.bbox("all")))
        self.scroll_canvas.bind("<Configure>", lambda e: self.scroll_canvas.itemconfigure(ventana, width=e.width))
        Texto(self.body, "Tu trabajo, tu negocio", 24, negrita=True).pack(anchor="w")
        Texto(self.body, "Compara planes y entiende cada peso. Demostración sin cobros.", 10, "muted").pack(anchor="w", pady=(6, 16))
        Texto(self.body, "Propuesta comercial pendiente de revisión laboral y fiscal. Si aplica el régimen de plataformas digitales, deben replantearse los cobros al profesional.", 10, "muted", wraplength=760).pack(anchor="w", pady=(0,16))
        segmentos = marco(self.body)
        segmentos.pack(fill="x", pady=(0, 16))
        self.paginas = {k:marco(self.body) for k in ("plan", "ingresos", "simulador")}
        self.botones = {}
        for clave, titulo in (("plan", "Mi plan"), ("ingresos", "Ingresos"), ("simulador", "Simulador")):
            boton = Boton(segmentos, titulo, lambda k=clave: self.select(k))
            boton.pack(side="left", padx=(0, 8))
            self.botones[clave] = boton
        self._construir_planes(self.paginas["plan"])
        self._construir_ingresos(self.paginas["ingresos"])
        self._construir_simulador(self.paginas["simulador"])
        self.apartados = self
        self.select("plan")
        self.actualizar()

    def select(self, clave):
        if isinstance(clave, int):
            clave = tuple(self.paginas)[clave]
        if clave not in self.paginas:
            return
        for k, pagina in self.paginas.items():
            pagina.pack_forget()
            self.botones[k].configure(style="Primary.TButton" if k == clave else "TButton")
        self.paginas[clave].pack(fill="both", expand=True)
        self.scroll_canvas.yview_moveto(0)

    def _construir_planes(self, parent):
        selector = Superficie(parent, padding=16)
        selector.pack(fill="x", pady=(0, 12))
        Texto(selector.cuerpo, "Profesional de ejemplo", 9, "muted").pack(anchor="w", pady=(0, 6))
        self.proveedor_combo = ttk.Combobox(selector.cuerpo, state="readonly")
        self.proveedor_combo.pack(fill="x")
        self.trabajadores = {t["id"]:t for t in datos.obtener_trabajadores()}
        self.nombres = {t["nombre"]:t["id"] for t in self.trabajadores.values()}
        self.proveedor_combo.configure(values=list(self.nombres))
        primero = self.trabajadores.get("1") or next(iter(self.trabajadores.values()))
        self.proveedor_combo.set(primero["nombre"])
        self.proveedor_combo.bind("<<ComboboxSelected>>", self.actualizar)
        self.estado_plan = Texto(selector.cuerpo, "", 10, "accent", negrita=True)
        self.estado_plan.pack(anchor="w", pady=(10, 0))
        planes = Rejilla(parent, minimo=310, maximo=2)
        planes.pack(fill="x")
        for nombre, precio, porcentaje, icon in (
            ("Básico", "$0 de mensualidad", datos.COMISION_PORCENTAJE, "wallet"),
            ("Pro", dinero(datos.PRECIO_PRO_CENTAVOS/100)+" / 30 días", datos.COMISION_PRO_PORCENTAJE, "sparkles")):
            card = Superficie(planes, padding=20)
            body = card.cuerpo
            Icono(body, icon, "#2563EB", 40).pack(anchor="w")
            Texto(body, nombre, 20, negrita=True).pack(anchor="w", pady=(12, 3))
            Texto(body, precio, 13, "accent", negrita=True).pack(anchor="w", pady=(0, 10))
            Texto(body, f"{porcentaje} % sobre mano de obra", 12, negrita=True).pack(anchor="w")
            Texto(body, "Materiales separados fuera de la base de comisión.\nEl porcentaje se conserva en cada cotización.", 9, "muted", wraplength=350).pack(anchor="w", pady=(8, 12))
            if nombre == "Pro":
                self.activar_btn = Boton(body, "Simular Pro", self.activar, principal=True)
                self.activar_btn.pack(fill="x")
            else:
                self.cancelar_btn = Boton(body, "Volver a Básico", self.cancelar)
                self.cancelar_btn.pack(fill="x")
            planes.agregar(card)
        Texto(parent, "Sin tarjeta ni renovación automática. Los importes de plataforma son brutos de demostración; el tratamiento fiscal requiere revisión.", 9, "muted", wraplength=900).pack(anchor="w", pady=(0, 16))
        self.nota_agenda = Texto(parent, "", 11, negrita=True)
        self.nota_agenda.pack(anchor="w", pady=(0, 10))
        agenda = marco(parent)
        agenda.pack(fill="x")
        self.agenda = AgendaTarjetas(agenda)

    def _construir_ingresos(self, parent):
        Texto(parent, "Ingresos de la demostración", 18, negrita=True).pack(anchor="w", pady=(0, 12))
        fila = Rejilla(parent, minimo=230, maximo=3)
        fila.pack(fill="x")
        self.ingresos = {}
        for clave, titulo in (("comisiones", "Comisiones"), ("suscripciones", "Periodos Pro"), ("total_ofivanta", "Total bruto de Ofivanta")):
            card = Superficie(fila, padding=20)
            Texto(card.cuerpo, titulo, 10, "muted").pack(anchor="w")
            valor = Texto(card.cuerpo, "$0.00", 24, "accent", negrita=True)
            valor.pack(anchor="w", pady=(8, 6))
            self.ingresos[clave] = valor
            fila.agregar(card)
        self.resumen = Texto(parent, "", 11, "muted", wraplength=900)
        self.resumen.pack(anchor="w", pady=12)
        Texto(parent, "Estos registros suman comisiones de servicios finalizados y periodos Pro de ejemplo. Son ingresos brutos simulados, no utilidad ni dinero recibido.", 10, "muted", wraplength=900).pack(anchor="w", pady=(0, 16))
        Boton(parent, "Revisar costos en el simulador", lambda:self.select("simulador"), principal=True).pack(anchor="w")

    def _construir_simulador(self, parent):
        card = Superficie(parent, padding=20)
        card.pack(fill="x")
        body = card.cuerpo
        Texto(body, "¿Qué plan te conviene?", 20, negrita=True).pack(anchor="w")
        Texto(body, "Modifica un escenario. No se realizan pagos ni se cambia tu plan.", 10, "muted").pack(anchor="w", pady=(6, 14))
        self.variables = {}
        campos = Rejilla(body, minimo=210, maximo=3)
        campos.pack(fill="x")
        for clave, titulo, inicial in (("labor", "Mano de obra por trabajo", "800"), ("materiales", "Materiales por trabajo", "0"),
                                       ("cantidad", "Trabajos en 30 días", "20"), ("extra", "Soporte, mapa y reservas / trabajo", "15"),
                                       ("cac", "Adquirir un cliente: presupuesto", "40"), ("repeticiones", "Trabajos esperados por cliente", "4")):
            caja = marco(campos, "surface")
            Texto(caja, titulo, 9, "muted", wraplength=230).pack(anchor="w", pady=(0, 5))
            var = tk.StringVar(value=inicial)
            ttk.Entry(caja, textvariable=var, width=12).pack(fill="x")
            self.variables[clave] = var
            campos.agregar(caja)
        self.importe_simulador = self.variables["labor"]
        self.connect = tk.BooleanVar(value=True)
        ttk.Checkbutton(body, text="Incluir escenario Connect: 4 dispersiones por profesional al mes", variable=self.connect, command=self.calcular).pack(anchor="w", pady=(0, 10))
        Boton(body, "Comparar escenario", self.calcular, principal=True).pack(anchor="w")
        self.comparacion = Texto(body, "", 11, "text", wraplength=900)
        self.comparacion.pack(anchor="w", pady=(16, 10))
        Texto(body, "Para Ofivanta: después de costos variables", 14, negrita=True).pack(anchor="w", pady=(6, 12))
        resultados = Rejilla(body, minimo=300, maximo=2)
        resultados.pack(fill="x")
        self.resultados_costos = {}
        for clave, nombre in (("basico", "Básico"), ("pro", "Pro")):
            resultado = Superficie(resultados, padding=16)
            Texto(resultado.cuerpo, nombre, 12, negrita=True).pack(anchor="w")
            valor = Texto(resultado.cuerpo, "", 23, "accent", negrita=True)
            valor.pack(anchor="w", pady=(8, 4))
            contexto = Texto(resultado.cuerpo, "", 9, "muted", wraplength=340)
            contexto.pack(anchor="w", pady=(0, 12))
            detalle = Texto(resultado.cuerpo, "", 10, "muted", wraplength=340)
            detalle.pack(anchor="w")
            self.resultados_costos[clave] = (valor, contexto, detalle)
            resultados.agregar(resultado)
        self.costos = Texto(body, "", 10, "muted", wraplength=900)
        self.costos.pack(anchor="w", pady=(0, 12))
        Texto(body, "Hipótesis: IVA16% incluido en ingresos de plataforma y acreditable en gastos. No calcula ISR, retenciones, nómina, seguros, infraestructura fija, Connect internacional ni cargos de Billing. El resultado puede ser negativo.", 9, "muted", wraplength=900).pack(anchor="w")
        Texto(body, "Connect supone un profesional activo y un periodo que coincide con un mes de cobro. Pro dura 30 días; cruzar dos meses puede cambiar ese costo.", 9, "muted", wraplength=900).pack(anchor="w", pady=(8, 0))
        Boton(body, "Consultar tarifas del proveedor de pagos", lambda:webbrowser.open("https://stripe.com/mx/pricing")).pack(anchor="w", pady=(12, 0))
        Boton(body, "Consultar costos de Connect", lambda:webbrowser.open("https://stripe.com/mx/connect/pricing")).pack(anchor="w", pady=(8, 0))
        self.calcular()

    def calcular(self):
        try:
            v = {k:var.get() for k, var in self.variables.items()}
            labor = _decimal(v["labor"], "la mano de obra")
            materiales = _decimal(v["materiales"], "los materiales")
            comparacion = datos.comparar_planes(str(labor+materiales), v["cantidad"], materiales=str(materiales))
            escenario = escenario_operativo(**v, usar_connect=self.connect.get())
        except (ValueError, OSError, datos.sqlite3.Error) as error:
            self.comparacion.configure(text=str(error))
            self.costos.configure(text="")
            for controles in self.resultados_costos.values():
                for control in controles:
                    control.configure(text="")
            return
        diferencia = comparacion["diferencia"]
        eleccion = f"Pro dejaría {dinero(diferencia)} más." if diferencia >= 0 else f"Básico dejaría {dinero(-diferencia)} más."
        umbral = comparacion["punto_equilibrio_mano_obra"]
        self.comparacion.configure(text=f"Para el profesional, antes de sus impuestos y gastos:\nBásico: {dinero(comparacion['neto_basico'])} · Pro: {dinero(comparacion['neto_pro'])}, ya descontando la cuota.\n{eleccion}\nPro iguala el costo de Básico con {dinero(umbral)} de mano de obra en 30 días.")
        for clave, nombre in (("basico", "Básico"), ("pro", "Pro")):
            r = escenario[clave]
            valor, contexto, detalle = self.resultados_costos[clave]
            valor.configure(text=dinero(r['contribucion']))
            por_trabajo = f"{dinero(r['por_trabajo'])} por trabajo · " if r['por_trabajo'] is not None else ""
            contexto.configure(text=por_trabajo+"Estimado antes de gastos fijos e ISR")
            detalle.configure(text=f"Ingreso sin IVA: {dinero(r['ingreso_sin_iva'])}\nProcesamiento: −{dinero(r['procesamiento'])}\nConnect: −{dinero(r['connect'])}\nOperación y reservas: −{dinero(r['operativo'])}\nAdquisición: −{dinero(r['adquisicion'])}")
        self.costos.configure(text="Payments de referencia: 3.6% + $3 por cargo nacional, antes de IVA. Connect, modalidad donde la plataforma controla precios: $35 por cuenta activa al mes y 0.25% + $12 por dispersión, antes de IVA. Incluye procesar la cuota Pro. Son hipótesis, no una cotización de proveedor ni una rentabilidad validada.")

    def activar(self):
        identificador = self.nombres.get(self.proveedor_combo.get())
        if not identificador:
            return
        if not messagebox.askyesno("Pro de demostración", "¿Activar 30 días de ejemplo por "+dinero(datos.PRECIO_PRO_CENTAVOS/100)+"? No se cobrará dinero ni se renovará automáticamente.", parent=self.winfo_toplevel()):
            return
        try:
            datos.activar_plan_pro(identificador)
        except (ValueError, OSError, datos.sqlite3.Error) as error:
            aviso_error(self, error)
            return
        self.actualizar()
        notificar_cambio(self)

    def cancelar(self):
        identificador = self.nombres.get(self.proveedor_combo.get())
        if not identificador:
            return
        if not messagebox.askyesno("Volver a Básico", "¿Desactivar Pro de ejemplo? Las cotizaciones anteriores mantienen su porcentaje y el periodo simulado sigue en el historial.", parent=self.winfo_toplevel()):
            return
        try:
            datos.cancelar_plan_pro(identificador)
        except (ValueError, OSError, datos.sqlite3.Error) as error:
            aviso_error(self, error)
            return
        self.actualizar()
        notificar_cambio(self)

    def actualizar(self, event=None):
        identificador = self.nombres.get(self.proveedor_combo.get())
        if not identificador:
            return
        plan = datos.obtener_plan(identificador)
        pro = plan["plan"] == "pro"
        self.estado_plan.configure(text="Pro de ejemplo · vence "+fecha_corta(plan["vence"]) if pro else "Básico · sin mensualidad")
        self.activar_btn.state(["disabled"] if pro else ["!disabled"])
        self.cancelar_btn.state(["!disabled"] if pro else ["disabled"])
        solicitudes = datos.obtener_agenda(identificador) if pro else []
        self.agenda.cargar(solicitudes)
        self.nota_agenda.configure(text="Agenda del profesional" if solicitudes else "Tu agenda aparecerá aquí" if pro else "Pro incluye agenda por profesional")
        r = datos.resumen_negocio()
        for clave, etiqueta in self.ingresos.items():
            etiqueta.configure(text=dinero(r[clave]))
        self.resumen.configure(text=f"{r['servicios_finalizados']} trabajos finalizados · {r['planes_activos']} planes activos de ejemplo")


def construir_negocio(parent):
    return Negocio(parent)
