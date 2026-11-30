Ofivanta. Nuevo Inicio, cuentas y ajustes

Actualizado el 22 de noviembre de 2026

El Inicio reúne un panel de solicitud y un mapa. Se elige el oficio, se escribe la dirección y se decide entre Ahora y Programar. También se puede comparar por hora o por servicio y ajustar la duración. Al abrir un formulario nuevo se conservan la dirección y las preferencias; un borrador que ya estaba empezado no se reemplaza automáticamente.

El catálogo tiene 20 oficios y 60 perfiles ficticios de varias ciudades de México. Cada oficio tiene al menos tres opciones. Las tarjetas muestran nombre, oficio, zona, opiniones, disponibilidad y precios de ejemplo, con botones para ver el perfil, solicitar y guardar un favorito. Las tarifas cambian entre profesionales. La llegada se acuerda al cotizar: no hay un tiempo calculado para esos perfiles.

Si hay una solicitud activa, el Inicio permite retomar el seguimiento de esa solicitud. El mapa y las etapas aparecen juntos, sin pestañas adicionales. Los controles del prestador se activan expresamente para probar la demostración. Las etapas incluyen confirmación, camino, llegada, trabajo y finalización. El recorrido animado y las posiciones de profesionales son ilustrativos; no proceden de personas conectadas a un servidor.

El diseño conserva el azul de Ofivanta, con tarjetas redondeadas, iconos consistentes y espaciado más claro. Se puede cambiar entre modo claro y oscuro y reducir las animaciones. Los componentes se reutilizan en las pantallas de acceso, perfil y ajustes. La fuente Inter se carga para la app, sin instalarla en Windows; si el sistema no la reconoce se usa Segoe UI. Las licencias y procedencias están en [assets/fonts](../assets/fonts/FUENTE.txt) y [assets/lucide](../assets/lucide/FUENTE.txt).

Crear cuenta e iniciar sesión funcionan localmente con correo y contraseña. El correo no se verifica. La contraseña no se guarda como texto: se deriva con PBKDF2 y una sal distinta para cada cuenta. Tras varios intentos fallidos se aplica una espera antes de volver a entrar. No hay recuperación de contraseña por correo ni sincronización entre dispositivos.

Google y Apple todavía no inician sesión. Para conectarlos se necesita registrar y configurar el proyecto con cada proveedor y probar su flujo real de autorización. No se deben pedir sus contraseñas dentro de Ofivanta. Las referencias son [OAuth para aplicaciones de escritorio de Google](https://developers.google.com/identity/protocols/oauth2/native-app) y [Sign in with Apple](https://developer.apple.com/documentation/signinwithapple/configuring-your-webpage-for-sign-in-with-apple).

Cada cuenta abre su propia base de servicios en una carpeta con un identificador UUID. El modo invitado utiliza otra base, compartida por quienes elijan ese modo en la computadora. Los archivos no están cifrados: esta separación dentro de la app no protege contra alguien que pueda leer los archivos del equipo.

Mi perfil guarda nombre, teléfono y dirección de casa. Ajustes guarda la apariencia, la reducción de movimiento y los avisos locales. Exportar o borrar desde Ayuda y seguridad solo afecta a los servicios de la cuenta abierta o del modo invitado. La cuenta, el perfil, sus ajustes y los respaldos siguen existiendo. Esta herramienta todavía no cubre una exportación o eliminación completa de los datos de la cuenta.

Se mantienen las cinco ventanas del profesor y Python con tkinter. main.py conecta el recorrido, diseno.py comparte los componentes, inicio_mapa.py organiza el Inicio y sesion.py contiene acceso, perfil y ajustes. tarjetas.py permite seleccionar perfiles, solicitudes y cotizaciones sin presentar una hoja de cálculo. El modelo de negocio se explica en el documento 10.

Los trabajadores, precios y recorridos animados son ejemplos. No se ofrecen verificaciones de identidad, una garantía general, soporte 24/7, pagos reales o seguimiento de teléfonos remotos. Los pendientes para un servicio comercial están en [la revisión legal](08_proteccion_y_requisitos_mexico.md).

La geometría se comprobó a 1040 por 720 y las pruebas usan bases temporales. La revisión final con capturas queda pendiente porque la sesión de Windows está bloqueada. No se incluyen capturas simuladas como evidencia de ejecución.
