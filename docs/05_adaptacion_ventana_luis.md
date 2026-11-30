Sesión 5. Menú principal e integración

Luis Ernesto Guerrero García

Equipo Ofivanta

Ventana asignada: src/app/main.py

Revisión del documento: 30 de noviembre de 2026.

Esta parte conecta las cinco ventanas del equipo. Luis tiene asignado el menú principal y la integración, por lo que su documento corresponde a main.py, aunque no sea una sexta ventana del mismo tipo que las demás.

Cómo era la base

La base tenía un menú con botones para abrir bienvenida, formulario, lista, tabla y Canvas. Las ventanas funcionaban por separado y necesitaban compartir datos para convertirse en una sola aplicación.

Esta captura del repositorio muestra la ventana de la base:

![Ventana original de Menú principal e integración](capturas/01_principal.png)

Diseño propuesto

El diseño propone una barra lateral con las secciones principales, un área central para mostrar cada ventana y un botón Volver. Las cinco partes del profesor deben seguir disponibles.

![Diseño propuesto de Menú principal e integración](capturas/05_luis_diseno_propuesto.png)

Cambios en el código base

1. Cambiar el título del menú y los textos para identificar el proyecto como Ofivanta.
2. Conectar win_home.py, win_form.py, win_list.py, win_table.py y win_canvas.py desde main.py.
3. Mostrar las secciones dentro de una sola ventana para evitar que se acumulen ventanas abiertas.
4. Agregar Volver y conservar los filtros o borradores al cambiar de pantalla.
5. Acordar con el equipo las funciones y los identificadores que pasan entre lista, formulario, tabla y Canvas.
6. Mantener la carga y el guardado en src/core, sin repetir un catálogo distinto en cada ventana.
7. Integrar el acceso local, el perfil y los ajustes con los mismos colores y estilos del resto de la app.
8. Revisar la ejecución desde main.py, la configuración de VS Code y las pruebas. Mantener el README y los documentos del equipo al día.

La siguiente captura se conserva como referencia de una versión adaptada anterior. No muestra todos los cambios de la app actual:

![Referencia de la ventana adaptada](capturas/12_inicio.png)

Cómo comprobar que funciona

Ejecutar python -m src.app.main y abrir las cinco ventanas desde el menú. Recorrer lista, formulario, tabla y Canvas con una solicitud ficticia. Volver a una pantalla anterior y comprobar que conserva su información. La revisión general se puede ejecutar con python -m unittest discover -s tests -v.

Por qué ayuda al proyecto

La integración hace que las partes del equipo se sientan como una sola app. Compartir datos y mantener una navegación parecida evita que el cliente se pierda o tenga que repetir lo que ya escribió.

La ventana indicada corresponde a la responsabilidad asignada en el equipo. La [guía de documentos](README.md) reúne la información actual de Ofivanta.
