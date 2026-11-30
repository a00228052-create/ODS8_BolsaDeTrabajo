Sesión 5. Tabla

Leonardo Alfaro García

Equipo Ofivanta

Ventana asignada: src/app/win_table.py

Revisión del documento: 30 de noviembre de 2026.

La ventana de tabla reúne los servicios que ha solicitado el cliente. Su función es ordenar los datos para revisar qué trabajo se pidió, con quién, para cuándo y en qué estado está.

Cómo era la base

La tabla de la base leía data/sample.csv y mostraba tres registros de ejemplo. El cliente todavía no podía consultar ahí lo que acababa de guardar desde el formulario.

Esta captura del repositorio muestra la ventana de la base:

![Ventana original de Tabla](capturas/05_tabla.png)

Diseño propuesto

El diseño propone un historial con filtros y acceso a los detalles de cada solicitud. En la app actual ese contenido se presenta como tarjetas para facilitar la lectura, pero sigue siendo la ventana de Tabla y conserva win_table.py.

![Diseño propuesto de Tabla](capturas/05_leonardo_diseno_propuesto.png)

Cambios en el código base

1. Cambiar los títulos y datos de prueba por información de las solicitudes de Ofivanta.
2. Leer las solicitudes guardadas por el formulario de Irma mediante los datos compartidos.
3. Mostrar oficio, trabajador, fecha, importe y estado, sin mezclar la estimación con una cotización aceptada.
4. Agregar filtros y un botón para actualizar la información.
5. Permitir abrir los detalles y revisar una cotización antes de aceptarla.
6. Conectar la solicitud seleccionada con el seguimiento de Jorge.
7. Permitir cancelar cuando el estado lo permita y solicitar confirmación antes de hacerlo.
8. Conservar la salida a CSV y avisar si no hay registros para exportar. data/sample.csv queda como ejemplo de la base.

La siguiente captura se conserva como referencia de una versión adaptada anterior. No muestra todos los cambios de la app actual:

![Referencia de la ventana adaptada](capturas/11_solicitudes.png)

Cómo comprobar que funciona

Guardar una solicitud desde el formulario y abrir Mis solicitudes. Debe aparecer con los mismos datos. Revisar sus detalles, aplicar un filtro y entrar a Seguimiento. Al exportar a CSV, comprobar que las columnas correspondan a los datos mostrados.

Por qué ayuda al proyecto

Tener las solicitudes ordenadas ayuda a no perder acuerdos ni confundir trabajos. El cliente puede volver a consultar lo que pidió y revisar su avance sin empezar otra solicitud.

La ventana indicada corresponde a la responsabilidad asignada en el equipo. La [guía de documentos](README.md) reúne la información actual de Ofivanta.
