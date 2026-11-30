Sesión 5. Canvas

Jorge Fernando Villalobos García

Equipo Ofivanta

Ventana asignada: src/app/win_canvas.py

Revisión del documento: 30 de noviembre de 2026.

La ventana Canvas se adapta para mostrar el seguimiento de un servicio. El dibujo deja de ser una práctica de figuras y pasa a servir como apoyo visual para ubicar el trabajo y entender sus etapas.

Cómo era la base

El Canvas de la base dibujaba un rectángulo, un óvalo, una línea y un texto. No estaba relacionado con los servicios ni recibía una solicitud seleccionada.

Esta captura del repositorio muestra la ventana de la base:

![Ventana original de Canvas](capturas/06_canvas.png)

Diseño propuesto

El diseño propone un mapa con controles y una sección con el estado del trabajo. Se debe distinguir el recorrido de demostración de cualquier ubicación que se comparta con permiso.

![Diseño propuesto de Canvas](capturas/05_jorge_diseno_propuesto.png)

Cambios en el código base

1. Cambiar el título y los dibujos de prueba por el seguimiento de una solicitud de Ofivanta.
2. Recibir el identificador de la solicitud desde la tabla de Leonardo.
3. Mostrar el oficio, el trabajador y el estado del trabajo seleccionado.
4. Usar Canvas para dibujar el mapa y sus marcadores, con controles de zoom y centrado.
5. Mostrar las etapas de la solicitud y actualizar la información cuando cambie el estado.
6. Mantener los controles del prestador de ejemplo separados de las acciones del cliente.
7. Identificar el movimiento de prueba como una simulación. No presentarlo como un trabajador conectado en tiempo real.
8. Pedir permiso antes de compartir el GPS del equipo y permitir detenerlo. El prototipo todavía no conecta teléfonos remotos.

La siguiente captura se conserva como referencia de una versión adaptada anterior. No muestra todos los cambios de la app actual:

![Referencia de la ventana adaptada](capturas/12_mapa.png)

Cómo comprobar que funciona

Abrir una solicitud desde la tabla y entrar a Seguimiento. Comprobar que se muestra el mismo trabajo. Probar zoom y centrado; después, con los controles de demostración, revisar el cambio de etapas. Para una exposición basta con datos ficticios y no hace falta activar el GPS real.

Por qué ayuda al proyecto

El mapa y las etapas ayudan a entender qué está pasando sin leer una tabla completa. La información debe ser clara para que el cliente no confunda una animación de prueba con una ubicación real.

La ventana indicada corresponde a la responsabilidad asignada en el equipo. La [guía de documentos](README.md) reúne la información actual de Ofivanta.
