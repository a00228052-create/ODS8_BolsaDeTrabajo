Sesión 5. Formulario

Irma Gloria Núñez Romo

Equipo Ofivanta

Ventana asignada: src/app/win_form.py

Revisión del documento: 30 de noviembre de 2026.

La ventana de formulario sirve para explicar qué trabajo necesita el cliente. Debe recibir el oficio y el trabajador elegidos en la lista y guardar la solicitud con información suficiente para preparar una cotización.

Cómo era la base

El formulario de la base pedía nombre y edad, revisaba los campos y guardaba el resultado en un archivo de texto. Esos datos no alcanzaban para describir un servicio del hogar.

Esta captura del repositorio muestra la ventana de la base:

![Ventana original de Formulario](capturas/03_formulario.png)

Diseño propuesto

El diseño separa los datos de contacto, el lugar y la descripción del trabajo. A un lado se muestra el oficio, el trabajador y el importe estimado, para revisar la selección antes de enviar.

![Diseño propuesto de Formulario](capturas/05_irma_diseno_propuesto.png)

Cambios en el código base

1. Cambiar los campos de nombre y edad por nombre, contacto, domicilio y descripción del trabajo.
2. Recibir el servicio y el trabajador desde win_list.py para no pedir que el cliente los escriba otra vez.
3. Agregar fecha, horario preferido, prioridad y modalidad de cobro.
4. Mostrar una estimación y aclarar que los materiales y el alcance deben confirmarse en la cotización.
5. Validar los campos y las horas antes de guardar. Si falta algo, indicar qué se debe corregir.
6. Agregar acceso a condiciones y privacidad, con casillas de aceptación que el usuario marque por su cuenta.
7. Guardar con las funciones compartidas de src/core/datos.py y permitir consultar la solicitud en la tabla de Leonardo.
8. Conservar el borrador al cambiar de sección y pedir revisión antes de enviar.

La siguiente captura se conserva como referencia de una versión adaptada anterior. No muestra todos los cambios de la app actual:

![Referencia de la ventana adaptada](capturas/11_formulario.png)

Cómo comprobar que funciona

Entrar por Buscar servicio, elegir a un trabajador y abrir el formulario. Revisar que coincidan el oficio y el trabajador. Intentar enviarlo vacío, corregir los datos y guardar una solicitud ficticia. Después debe aparecer en Mis solicitudes.

Por qué ayuda al proyecto

Un formulario claro evita que el cliente tenga que repetir información y ayuda al trabajador a entender el problema antes de cotizar. También permite acordar mejor lo que se hará y dónde.

La ventana indicada corresponde a la responsabilidad asignada en el equipo. La [guía de documentos](README.md) reúne la información actual de Ofivanta.
