Ofivanta

Ofivanta es nuestro proyecto de una app para buscar servicios del hogar. La idea es que una persona pueda comparar opciones, explicar lo que necesita y revisar una cotización antes de confirmar el trabajo.

La versión actual usa Python y tkinter. Conserva las cinco ventanas del proyecto del profesor, pero las muestra dentro de una sola ventana. El catálogo tiene 20 oficios y 60 perfiles de ejemplo.

Para abrirla

Necesitas Python 3.10 o posterior con tkinter. Desde la carpeta del proyecto ejecuta:

```text
python -m src.app.main
```

En Windows también puedes abrir iniciar_ofivanta.bat. No hay paquetes adicionales que instalar.

Cómo probarla

1. Entra como invitado o crea una cuenta local con datos ficticios.
2. En Inicio elige un oficio y pulsa Comparar profesionales.
3. Revisa un perfil, elige al trabajador y describe el servicio.
4. Envía la solicitud. Después aparecerá en Mis solicitudes.
5. En Seguimiento puedes activar el prestador de ejemplo, crear una cotización y probar el avance. La cotización se acepta desde Mis solicitudes.

Los filtros y los formularios sin enviar se conservan al cambiar de sección. Puedes buscar por zona o nombre, guardar favoritos, comparar tarifas y dejar una opinión después de terminar una solicitud.

Qué es de ejemplo

Los trabajadores, las tarifas y los recorridos animados son ficticios. La app no realiza cobros ni conecta teléfonos de profesionales. Google y Apple todavía no están integrados. El GPS opcional corresponde al equipo que da permiso; no calcula llegadas reales.

Los datos se guardan en esta computadora. Cada cuenta tiene sus servicios separados y el modo invitado comparte una base local. Las contraseñas se guardan como derivaciones con sal, pero los archivos no están cifrados. Usa ejemplos y no subas las bases de data al repositorio. Exportar o borrar servicios no elimina la cuenta ni sus respaldos.

Documentación y exposición

La [guía de documentos](docs/README.md) indica qué leer y cuáles archivos pertenecen a sesiones anteriores. La propuesta de negocio está en el [documento 14](docs/14_propuesta_para_exponer.md) y los pendientes legales en el [15](docs/15_plan_legal_y_responsabilidades.md). Las comisiones y el plan Pro son propuestas sujetas a revisión antes de operar.

La presentación, el guion y la demostración están en entregas/shark_tank. Su archivo Como_exponer.txt explica cómo usarlos. Las capturas antiguas se conservan como parte del avance del proyecto.

Para comprobar el proyecto

```text
python -m unittest discover -s tests -v
```

Las pruebas usan bases temporales y necesitan tkinter. No activan el GPS real. Inter y Lucide conservan sus licencias en assets/fonts y assets/lucide.
