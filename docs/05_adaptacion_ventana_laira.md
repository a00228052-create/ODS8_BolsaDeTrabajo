Sesión 5. Bienvenida

Laira Fernanda Barroso Villa

Equipo Ofivanta

Ventana asignada: src/app/win_home.py

Revisión del documento: 30 de noviembre de 2026.

La ventana de bienvenida es lo primero que encuentra el usuario al entrar. En Ofivanta debe explicar para qué sirve la app y ayudar a empezar una solicitud sin tener que buscar entre muchos botones.

Cómo era la base

La base mostraba un texto de bienvenida y un botón para abrir un mensaje. Servía para practicar etiquetas y eventos, pero todavía no ayudaba a buscar un servicio.

Esta captura del repositorio muestra la ventana de la base:

![Ventana original de Bienvenida](capturas/02_home.png)

Diseño propuesto

El diseño propone un saludo corto, una solicitud rápida y accesos a los oficios. El usuario elige qué necesita, escribe una dirección de ejemplo y pasa a comparar trabajadores.

![Diseño propuesto de Bienvenida](capturas/05_laira_diseno_propuesto.png)

Cambios en el código base

1. Cambiar la bienvenida y el título por los textos de Ofivanta.
2. Agregar el logo y usar los mismos colores y botones que el resto de las ventanas.
3. Cambiar el mensaje de prueba por una solicitud rápida con oficio, dirección, modalidad de cobro y horas estimadas.
4. Conectar el botón Comparar profesionales con la lista de Gonzalo y pasar la selección.
5. Mostrar accesos a los oficios y a las solicitudes que ya tiene el usuario.
6. Mostrar el mapa como apoyo y explicar cuándo se trata de datos de ejemplo.
7. Mantener win_home.py como entrada de esta ventana. La pantalla actual también se apoya en inicio_mapa.py.

La siguiente captura se conserva como referencia de una versión adaptada anterior. No muestra todos los cambios de la app actual:

![Referencia de la ventana adaptada](capturas/12_inicio.png)

Cómo comprobar que funciona

Desde el menú principal, abrir Inicio, elegir Plomería y pulsar Comparar profesionales. La lista debe abrirse con ese oficio y conservar los datos de la solicitud rápida. Una duración incorrecta debe mostrar un aviso y permitir corregirla.

Por qué ayuda al proyecto

Una bienvenida útil ayuda a entender la app desde el primer momento. Si la persona puede empezar su búsqueda ahí mismo, necesita menos pasos para encontrar a alguien que le ayude en su casa.

La ventana indicada corresponde a la responsabilidad asignada en el equipo. La [guía de documentos](README.md) reúne la información actual de Ofivanta.
