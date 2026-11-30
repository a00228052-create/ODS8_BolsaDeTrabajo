"""Etapas de la demostración; nunca representan señales de un prestador remoto."""
from . import datos

ETAPAS = ('confirmado', 'en_camino', 'llego', 'en_trabajo', 'finalizado')
TITULOS = {'confirmado':'Servicio confirmado', 'en_camino':'En camino', 'llego':'Llegó al domicilio',
           'en_trabajo':'Trabajo en curso', 'finalizado':'Trabajo finalizado'}


def preparar(db_path=None):
    datos.inicializar_base(db_path)
    with datos.conexion(db_path) as con:
        con.execute('''CREATE TABLE IF NOT EXISTS avance_demostracion (
            solicitud_id TEXT PRIMARY KEY REFERENCES solicitudes(id), etapa TEXT NOT NULL,
            actualizada_en TEXT NOT NULL)''')


def _identificador(solicitud_id):
    if not isinstance(solicitud_id, str) or not solicitud_id.strip():
        raise ValueError('No se encontró la solicitud.')
    return solicitud_id


def _etapa(estado, fila):
    if estado == 'cotizacion_aceptada':
        return fila['etapa'] if fila and fila['etapa'] in ETAPAS[:3] else 'confirmado'
    return {'pendiente':'pendiente', 'cotizada':'cotizada', 'en_proceso':'en_trabajo',
            'completada':'finalizado', 'cancelada':'cancelada'}[estado]


def _consultar(con, solicitud_id):
    solicitud = con.execute('SELECT estado,creada_en FROM solicitudes WHERE id=?', (solicitud_id,)).fetchone()
    if not solicitud:
        raise ValueError('No se encontró la solicitud.')
    fila = con.execute('SELECT * FROM avance_demostracion WHERE solicitud_id=?', (solicitud_id,)).fetchone()
    etapa = _etapa(solicitud['estado'], fila)
    if fila and fila['etapa'] == etapa:
        fecha = fila['actualizada_en']
    else:
        ultimo = con.execute('SELECT fecha FROM movimientos WHERE solicitud_id=? ORDER BY id DESC LIMIT 1',
                             (solicitud_id,)).fetchone()
        fecha = ultimo['fecha'] if ultimo else solicitud['creada_en']
    return {'etapa':etapa, 'titulo':TITULOS.get(etapa, datos.ESTADOS[solicitud['estado']]),
            'actualizada_en':fecha, 'es_demo':True}, solicitud['estado']


def obtener(solicitud_id, db_path=None):
    solicitud_id = _identificador(solicitud_id)
    preparar(db_path)
    with datos.conexion(db_path) as con:
        con.execute('BEGIN')
        return _consultar(con, solicitud_id)[0]


def avanzar(solicitud_id, db_path=None):
    solicitud_id = _identificador(solicitud_id)
    preparar(db_path)
    with datos.conexion(db_path) as con:
        # Estado, etapa e historial se confirman juntos; no queda una etapa parcial.
        con.execute('BEGIN IMMEDIATE')
        actual, estado = _consultar(con, solicitud_id)
        if actual['etapa'] not in ETAPAS[:-1]:
            raise ValueError('Primero revisa y acepta una cotización. Las solicitudes cerradas no pueden avanzar.')
        nueva = ETAPAS[ETAPAS.index(actual['etapa'])+1]
        destino = {'en_trabajo':'en_proceso', 'finalizado':'completada'}.get(nueva, estado)
        permitidos = {'en_camino':('cotizacion_aceptada',), 'llego':('cotizacion_aceptada',),
                      'en_trabajo':('cotizacion_aceptada',), 'finalizado':('en_proceso',)}
        if estado not in permitidos[nueva]:
            raise ValueError('La solicitud cambió de estado. Actualiza el seguimiento.')
        fecha = datos.ahora()
        if destino != estado:
            con.execute('UPDATE solicitudes SET estado=? WHERE id=?', (destino, solicitud_id))
        con.execute('''INSERT INTO avance_demostracion VALUES (?,?,?)
            ON CONFLICT(solicitud_id) DO UPDATE SET etapa=excluded.etapa,actualizada_en=excluded.actualizada_en''',
            (solicitud_id,nueva,fecha))
        con.execute('INSERT INTO movimientos(solicitud_id,estado,detalle,fecha) VALUES (?,?,?,?)',
                    (solicitud_id,destino,'Demostración: '+TITULOS[nueva],fecha))
        return _consultar(con, solicitud_id)[0]
