"""Abre una demostración con datos ficticios separados de tus cuentas."""
from pathlib import Path
import sys
import tempfile

ubicacion=Path(__file__).resolve()
candidatos=list(ubicacion.parents)
candidatos += [p/n for p in ubicacion.parents for n in ('Ofivanta','Ofivanta_desde_GitHub')]
proyecto=next((p for p in candidatos if (p/'src/app/main.py').exists()),None)
if proyecto is None:
    raise SystemExit('Descomprime App_Ofivanta.zip y deja la carpeta Ofivanta junto a este archivo.')
sys.path.insert(0,str(proyecto))
from src.core import datos, cuentas
from src.app.main import main

with tempfile.TemporaryDirectory(prefix='ofivanta_demo_') as carpeta:
    datos.DB_path=Path(carpeta)/'servicios.sqlite3'
    cuentas.DB_CUENTAS=Path(carpeta)/'cuentas.sqlite3'
    sid=datos.guardar_solicitud('Cliente ficticio','demo@example.test','Domicilio ficticio de exposición',
        'Revisión de una fuga de ejemplo','serv-plomeria','1',acepta_politicas=True)
    q=datos.registrar_cotizacion(sid,800,False,'Revisión y reparación básica de ejemplo. Materiales no incluidos.')
    datos.aceptar_cotizacion(q)
    main(requerir_sesion=False)
