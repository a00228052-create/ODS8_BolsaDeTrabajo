"""Tarifas ilustrativas para comparar profesionales; no son precios de mercado."""
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from hashlib import sha256

from . import datos

VERSION = "2026-11-20"
MODALIDADES = ("hora", "servicio")
BASES_HORA = {
    "serv-plomeria": 180, "serv-electricidad": 210, "serv-limpieza": 130,
    "serv-reparaciones": 160, "serv-pintura": 170, "serv-carpinteria": 230,
    "serv-jardineria": 140, "serv-cerrajeria": 220, "serv-aire-acondicionado": 260,
    "serv-electrodomesticos": 240, "serv-albanileria": 190,
    "serv-impermeabilizacion": 210, "serv-mudanzas": 250, "serv-fumigacion": 230,
    "serv-herreria": 250, "serv-vidrieria": 230, "serv-tapiceria": 220,
    "serv-internet": 180, "serv-paneles-solares": 300, "serv-piscinas": 220,
}


def validar_horas(horas):
    if isinstance(horas, bool):
        raise ValueError("Elige de media hora a doce horas, en intervalos de media hora.")
    try:
        valor = Decimal(str(horas).replace(',', '.'))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Escribe una cantidad válida de horas.") from None
    if not valor.is_finite() or not Decimal("0.5") <= valor <= 12 or valor % Decimal("0.5"):
        raise ValueError("Elige de media hora a doce horas, en intervalos de media hora.")
    return valor


def validar_modalidad(modalidad):
    if modalidad not in MODALIDADES:
        raise ValueError("Elige cobro por hora o por servicio.")
    return modalidad


def _centavos(valor):
    return int((Decimal(str(valor))*100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def preparar(db_path=None):
    """Crea tarifas una sola vez; no reescribe las que ya estén guardadas."""
    trabajadores = datos.obtener_trabajadores(db_path=db_path)
    with datos.conexion(db_path) as con:
        con.execute('''CREATE TABLE IF NOT EXISTS tarifas_demo (
            trabajador_id TEXT NOT NULL, servicio_id TEXT NOT NULL,
            hora_centavos INTEGER NOT NULL CHECK(hora_centavos>0),
            visita_centavos INTEGER NOT NULL CHECK(visita_centavos>=0),
            servicio_centavos INTEGER NOT NULL CHECK(servicio_centavos>0),
            minimo_horas REAL NOT NULL DEFAULT 1 CHECK(minimo_horas>=0.5),
            PRIMARY KEY(trabajador_id,servicio_id),
            FOREIGN KEY(trabajador_id,servicio_id)
                REFERENCES trabajador_servicio(trabajador_id,servicio_id))''')
        for trabajador in trabajadores:
            numero = (int(trabajador["id"]) if trabajador["id"].isdigit() else
                      int.from_bytes(sha256(trabajador["id"].encode()).digest()[:2], "big"))
            base = Decimal(BASES_HORA.get(trabajador["servicio_id"], 180))
            hora = _centavos(base*(Decimal(100)+Decimal(numero % 6)*7)/100)
            visita = (40+(numero % 4)*20)*100
            fijo = int((Decimal(hora)*Decimal("2.5")).quantize(Decimal("1"), rounding=ROUND_HALF_UP))+visita
            con.execute("INSERT OR IGNORE INTO tarifas_demo VALUES (?,?,?,?,?,?)",
                        (trabajador["id"], trabajador["servicio_id"], hora, visita, fijo, 1))


def _estimar(trabajador, tarifa, horas, modalidad):
    horas_cobradas = max(horas, Decimal(str(tarifa["minimo_horas"])))
    visita = tarifa["visita_centavos"]
    if modalidad == "hora":
        trabajo = int((Decimal(tarifa["hora_centavos"])*horas_cobradas).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
        total = trabajo+visita
    else:
        total = tarifa["servicio_centavos"]
        trabajo = total-visita
    return dict(trabajador, tarifa_hora=tarifa["hora_centavos"]/100,
                precio_servicio=tarifa["servicio_centavos"]/100, visita=visita/100,
                estimado=total/100, mano_obra=total/100, trabajo=trabajo/100,
                materiales=0, materiales_por_confirmar=True,
                modalidad=modalidad, horas=float(horas), horas_cobradas=float(horas_cobradas),
                minimo_horas=float(tarifa["minimo_horas"]), es_ejemplo=True,
                alcance_servicio="Intervención básica de ejemplo; alcance por acordar antes de confirmar.")


def obtener_ofertas(servicio_id=None, busqueda="", horas=2, modalidad="hora", db_path=None):
    horas = validar_horas(horas)
    validar_modalidad(modalidad)
    preparar(db_path)
    trabajadores = datos.obtener_trabajadores(servicio_id, busqueda, db_path=db_path)
    with datos.conexion(db_path) as con:
        tarifas = {(t["trabajador_id"], t["servicio_id"]): dict(t)
                   for t in con.execute("SELECT * FROM tarifas_demo")}
    ofertas = [_estimar(t, tarifas[(t["id"], t["servicio_id"])], horas, modalidad) for t in trabajadores]
    return sorted(ofertas, key=lambda t: (not t["disponible"], t["estimado"], datos.texto_busqueda(t["nombre"])))


def estimar_trabajador(trabajador_id, servicio_id, horas=2, modalidad="hora", db_path=None):
    ofertas = obtener_ofertas(servicio_id, horas=horas, modalidad=modalidad, db_path=db_path)
    oferta = next((t for t in ofertas if t["id"] == str(trabajador_id)), None)
    if oferta is None:
        raise ValueError("No se encontró una tarifa para el trabajador y el oficio elegidos.")
    return oferta


def preparar_snapshot(trabajador_id, servicio_id, horas=2, modalidad="hora", db_path=None):
    oferta = estimar_trabajador(trabajador_id, servicio_id, horas, modalidad, db_path)
    claves = ("tarifa_hora", "precio_servicio", "visita", "trabajo", "estimado", "mano_obra",
              "materiales", "materiales_por_confirmar", "modalidad", "horas", "horas_cobradas",
              "minimo_horas", "es_ejemplo", "alcance_servicio")
    return dict({k: oferta[k] for k in claves}, version=VERSION, moneda="MXN",
                trabajador_id=str(trabajador_id), servicio_id=str(servicio_id),
                calculada_en=datos.ahora(), requiere_cotizacion=True)
