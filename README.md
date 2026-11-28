# Achs Go · app nativa (Android e iOS)

Proyecto listo para compilar Achs Go como app nativa con **Capacitor**, a partir de la misma app del prototipo. Genera:

- **APK** para instalar directo en Android (pruebas o distribución interna).
- **AAB** para publicar en **Google Play**.
- **App iOS** para **TestFlight** y la **App Store**.
- La carpeta `www/` también funciona como **app web instalable (PWA)** si se publica en un dominio HTTPS de ACHS.

## Qué incluye

| Archivo | Para qué |
|---|---|
| `www/index.html` | La app completa (Achs Go), con fuentes ACHS incluidas |
| `www/manifest.webmanifest`, `www/sw.js`, `www/icons/` | Instalación como PWA y funcionamiento sin conexión |
| `capacitor.config.json` | Identificador `cl.achs.go`, nombre y configuración de avisos |
| `package.json` | Capacitor 7 y los complementos: notificaciones locales, archivos, compartir y pantalla de inicio |
| `resources/icon.png`, `resources/splash.png` | Ícono y pantalla de inicio con el logo Achs, para generar todos los tamaños |
| `www/vendor/pdf-lib.min.js` | Librería para generar los documentos en PDF sin internet (incluida) |
| `scripts/vendor.js` | Copia las librerías de Excel y PDF para exportar sin internet |
| `.github/workflows/publicar-web.yml` | Publica la app web (PWA) en GitHub Pages para el piloto |

## Requisitos

- Node.js 20 o superior.
- **Android:** Android Studio (Ladybug o superior) con JDK 21 y el SDK de Android 35.
- **iOS:** un Mac con Xcode 16 o superior y una cuenta de Apple Developer.

## Compilar el APK (Android)

```bash
npm install
npx cap add android
npm run iconos        # genera íconos y pantalla de inicio en todos los tamaños
npm run apk
```

El APK queda en `android/app/build/outputs/apk/debug/app-debug.apk`. Se instala en el celular habilitando "Instalar apps desconocidas".

En `android/app/src/main/AndroidManifest.xml` agrega estos permisos, para que los avisos lleguen a la hora exacta en Android 12 o superior:

```xml
<uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
<uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM" />
<uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED" />
```

## Compilar gratis en la nube (sin instalar nada)

El proyecto incluye `.github/workflows/compilar-apk.yml`: GitHub compila el APK en sus servidores, gratis (2.000 minutos al mes en repositorios privados).

1. Crea una cuenta en github.com y un repositorio **privado** llamado `achs-go-app`.
2. En el repositorio: **Add file > Upload files** y arrastra todo el contenido de la carpeta `achs-go-app`. Luego **Commit changes**.
3. Si la carpeta `.github` no se subió (en Mac viene oculta), ve a **Actions > set up a workflow yourself**, pega el contenido de `compilar-apk.yml` y guárdalo.
4. Ve a **Actions > Compilar APK Achs Go > Run workflow**. Tarda entre 5 y 10 minutos.
5. Abre la ejecución terminada (marca verde) y descarga **achs-go-apk** en la sección Artifacts. Dentro está `app-debug.apk`.

## Actualizar la app con nuevas versiones

Android solo instala una versión nueva encima de la anterior si viene **firmada con la misma llave** y tiene un número de versión mayor. Si la llave cambia, hay que desinstalar la app, y al desinstalarla **se borran los datos guardados en el celular**.

### Una sola vez: crear la llave de ACHS

1. En GitHub: **Actions > Crear llave de firma (una sola vez) > Run workflow**.
2. Descarga el resultado en Artifacts. Abre `ANDROID_KEYSTORE_BASE64.txt` y `ANDROID_KEYSTORE_PASSWORD.txt`.
3. En **Settings > Secrets and variables > Actions > New repository secret** crea dos secretos:
   - `ANDROID_KEYSTORE_BASE64`: el contenido del primer archivo.
   - `ANDROID_KEYSTORE_PASSWORD`: el contenido del segundo.
4. Guarda `achs-go.keystore` y la clave en el gestor de contraseñas de TI. Sin esa llave no se puede publicar ninguna actualización, ni en Google Play.
5. Borra esa ejecución de Actions (menú **…** > Delete workflow run) y elimina los archivos de tu computador.

Desde ahí, cada compilación sale firmada y con número de versión automático (`1.0.<número de ejecución>`). La versión se ve al final de la Carpeta.

### Cada vez que haya una versión nueva

1. Reemplaza `www/index.html` en GitHub con la versión nueva (**Add file > Upload files** dentro de la carpeta `www`) y haz commit.
2. La compilación parte sola. Descarga el APK nuevo en Actions > Artifacts.
3. Distribúyelo. Al abrirlo, el celular ofrece **Actualizar** y se conservan los datos.

Si alguien instaló un APK de prueba (firmado sin la llave de ACHS), debe hacer **Carpeta > Descargar respaldo**, desinstalar, instalar la versión firmada y luego **Restaurar respaldo**.

## Piloto con empresas reales

La versión de Claude solo permite guardar datos a personas de tu organización. Para que prueben empresas reales, usa la app instalada (APK) o publica la versión web.

### Cómo llega la app a las empresas

| Vía | Para quién | Cómo |
|---|---|---|
| **APK** | Celulares Android | Comparte el APK de Actions > Artifacts por un enlace (Drive, correo). Mejor aún: súbelo a **Google Play > Prueba cerrada** e invita a las empresas por correo. |
| **App web (PWA)** | iPhone, Android y computador | Ejecuta **Actions > Publicar app web (PWA)**. Queda en `https://<tu-usuario>.github.io/achs-go-app/`. Desde el celular se instala con "Agregar a pantalla de inicio" y funciona sin conexión. Activa una vez **Settings > Pages > Source: GitHub Actions**. En repositorios privados requiere un plan pagado de GitHub; si no lo tienes, usa Cloudflare Pages o Netlify (gratis) apuntando a la carpeta `www/`. |

### Qué pasa al instalar

1. La empresa crea su **usuario maestro** y guarda su código de recuperación.
2. Acepta los **términos del piloto**. Puede autorizar, de forma opcional, compartir el detalle de lo que registra.
3. Usa la app. Sus datos quedan solo en su dispositivo.
4. Cada semana la app le recuerda **Enviar reporte al equipo Achs Go**: genera un archivo que la empresa te manda por correo o WhatsApp. Por defecto es solo un resumen, sin nombres de personas, accidentes ni denuncias. Con el permiso, incluye el detalle.
5. Tú cargas esos reportes en **Carpeta > Panel de administración > Cargar reportes** (versión de Claude). Se suman al panel y al embudo de uso; con detalle, puedes ver lo registrado en solo lectura.

### Acceso de los trabajadores desde su celular

Cada empresa puede invitar a su equipo en **Tu equipo > Dar acceso a tu equipo desde su celular**:

1. Elige a la persona y su **perfil** (persona trabajadora, supervisor, comité o delegado, encargado). La app aplica la **matriz de perfiles**: por ejemplo, solo encargado y supervisor emiten permisos de trabajo.
2. Genera la invitación (archivo) y envíasela junto con el enlace para instalar Achs Go.
3. La persona abre la app, elige **Me invitó mi empresa**, carga el archivo y crea su contraseña.
4. En su celular reporta riesgos (con foto), hace inspecciones, AST y permisos según su perfil, y firma su información de riesgos, la difusión del PTP y la recepción de EPP.
5. Toca **Enviar a mi empresa** y manda el archivo. La empresa lo carga en **Acceso de tus trabajadores > Cargar archivos**: todo se suma a sus registros y los hallazgos pasan al PTP.

No es en tiempo real: la información viaja cuando la persona envía. Un riesgo grave e inminente siempre se avisa primero por teléfono.

### Antes de invitar empresas

- **Legal ACHS** debe validar los términos del piloto (en la app) y el tratamiento de los reportes con detalle, que incluyen datos personales de trabajadores.
- Define quién recibe los reportes, dónde se guardan y cuándo se eliminan al terminar el piloto.
- Elige empresas acompañadas por su experto o experta ACHS.

## Publicar en Google Play

1. Crea la llave de firma: `keytool -genkey -v -keystore achs-go.keystore -alias achsgo -keyalg RSA -keysize 2048 -validity 10000`. Guárdala en un lugar seguro: sin ella no se pueden publicar actualizaciones.
2. Configura la firma en `android/app/build.gradle` (`signingConfigs`) o desde Android Studio, en Build > Generate Signed Bundle.
3. Ejecuta `npm run aab`. El archivo queda en `android/app/build/outputs/bundle/release/app-release.aab`.
4. En Google Play Console crea la app y sube el AAB a "Prueba interna". Completa la ficha, la clasificación de contenido y el formulario de Seguridad de los datos.

## Compilar y publicar en iOS

```bash
npx cap add ios
npm run ios          # abre el proyecto en Xcode
```

En Xcode elige el equipo de ACHS en Signing & Capabilities y ejecuta Product > Archive. Luego sube el archivo a App Store Connect, prueba en TestFlight y envía a revisión.

## Cómo funciona como app instalada

| Función | En la app nativa |
|---|---|
| Todos los módulos (diagnóstico, MIPER, PTP, inspecciones, accidentes, carpeta, tablero) | Sí |
| **Notificaciones en el celular** | Sí. En el Tablero, "Activar avisos en este celular" programa avisos a las 9:00, 7 días antes, 1 día antes y el mismo día de cada vencimiento, más un aviso diario si hay algo vencido. Funciona sin servidor. |
| Descargas (MIPER en formato Guía ISP, reporte, Excel, documentos en PDF con marca Achs y firmas) | Sí. Se guardan y se abre el menú para compartir. |
| Firma en pantalla (aprobaciones, información de riesgos, entrega de EPP) | Sí. La firma queda guardada en el celular y sale en los PDF. |
| Enlaces a calendario | Sí |
| Usuarios e inicio de sesión | Sí. Al instalar se crea un **usuario maestro** (correo y contraseña) y se entrega un código de recuperación. El maestro crea los usuarios del equipo con su perfil. La app pide iniciar sesión cada vez que se abre y la cierra tras 15 minutos sin uso. |
| Datos | Se guardan **en el celular**. No se sincronizan con otros dispositivos. Recomienda exportar respaldos. |
| IA (foto de puestos, cédula, propuestas de medidas, investigación), dictado por voz, adjuntar fotos y archivos, perfiles con inicio de sesión | **No.** Hoy los entrega el entorno de Claude. En la app nativa requieren un backend de ACHS: inicio de sesión, base de datos, almacenamiento de archivos y un servicio de IA. Mientras no exista, esos botones no aparecen. |

## Antes de publicar en las tiendas

- **Cuentas a nombre de ACHS:** Apple Developer Program para organizaciones (USD 99 al año; requiere número D-U-N-S) y Google Play Console (USD 25, pago único).
- **Política de privacidad** publicada en una URL de ACHS, alineada con la Ley 19.628 y la Ley 21.719. Es obligatoria en ambas tiendas.
- **Declaraciones de datos:** "Seguridad de los datos" en Google Play y "Privacidad de la app" en App Store. Achs Go maneja datos de salud, accidentes y RUN.
- **Revisión de Apple:** la pauta 4.2 rechaza apps que solo muestran una web. Achs Go la cumple mejor con las notificaciones locales, el menú para compartir y el trabajo sin conexión; si Apple objeta, el siguiente paso es sumar cámara y notificaciones push.
- **Validaciones de contenido:** plantillas de riesgos, criterios de madurez y textos legales validados por Prevención y Legal de ACHS.

## Alternativa sin tiendas: PWA

Publica la carpeta `www/` en un dominio HTTPS (por ejemplo, go.achs.cl). Desde el celular se instala con "Agregar a pantalla de inicio" y funciona sin conexión. Con [PWABuilder](https://www.pwabuilder.com) se puede generar desde esa URL un paquete para Google Play sin usar Capacitor. En iPhone, las notificaciones de una PWA requieren un servidor de push.
