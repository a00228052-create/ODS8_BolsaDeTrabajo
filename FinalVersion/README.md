Ofivanta. Versión final del proyecto integrador

Esta carpeta contiene la aplicación completa y la presentación de la exposición.
La presentación está en PDF y también en PowerPoint para poder editarla.

Para ejecutar la aplicación

Necesitas Python 3.10 o posterior con tkinter. Abre una terminal dentro de
FinalVersion y ejecuta:

    python -m src.app.main

En Windows también puedes abrir iniciar_ofivanta.bat. No necesitas instalar
paquetes de Python adicionales. Conserva src, assets y data en esta carpeta.
La app crea sus bases locales al ejecutarse por primera vez.

Para probarla, entra como invitado, busca un oficio, elige un profesional y
envía una solicitud con datos de ejemplo. En Mis solicitudes puedes revisar
las cotizaciones. En Seguimiento puedes probar el avance con el prestador
de demostración. Los perfiles, las opiniones iniciales y las rutas son ejemplos.
Esta versión no procesa pagos ni conecta GPS de profesionales reales.

Las cinco ventanas del profesor se conservan en src/app:
win_home.py, win_form.py, win_list.py, win_table.py y win_canvas.py.
main.py contiene el menú principal. Los módulos compartidos están en src/core.
La documentación de cada integrante está en la carpeta docs del repositorio.

Para ejecutar las pruebas desde FinalVersion:

    python -m unittest discover -s tests -v

Equipo Ofivanta
Laira Fernanda Barroso Villa
Irma Gloria Núñez Romo
Gonzalo Martínez Zermeño
Leonardo Alfaro García
Jorge Fernando Villalobos García
Luis Ernesto Guerrero García
