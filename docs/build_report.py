#!/usr/bin/env python3
"""Genera docs/reporte.html (luego se imprime a PDF con Playwright)."""
import html, os, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = "../store-assets"

def code(s): return f'<pre><code>{html.escape(s.strip())}</code></pre>'
def read(p): return open(os.path.join(ROOT, p), encoding="utf-8").read()

workflow = read(".github/workflows/android-release.yml")
gradle_sign = """signingConfigs {
    create("release") {
        val path = secret("storeFile", "KEYSTORE_PATH")
        if (path != null) {
            storeFile = rootProject.file(path)
            storePassword = secret("storePassword", "KEYSTORE_PASSWORD")
            keyAlias = secret("keyAlias", "KEY_ALIAS")
            keyPassword = secret("keyPassword", "KEY_PASSWORD")
        }
    }
}
buildTypes {
    release {
        isMinifyEnabled = true
        isShrinkResources = true
        signingConfig = signingConfigs.getByName("release")
    }
}"""

devices = [("android-phone", "Teléfono Android · 1080×1920 (9:16)"),
           ("android-tablet-7", "Tablet 7\" · 1200×1920"),
           ("android-tablet-10", "Tablet 10\" · 1600×2560"),
           ("ios-iphone-6.9", "iPhone 6.9\" · 1290×2796"),
           ("ios-ipad-13", "iPad 13\" · 2064×2752")]
gallery = ""
for d, label in devices:
    imgs = "".join(f'<img src="{A}/screenshots/{d}/{d}-0{i}.png">' for i in range(1, 6))
    gallery += f'<div class="gal"><div class="gl">{label}</div><div class="gi">{imgs}</div></div>'

long_desc = """¿Quieres beber más agua, leer todos los días o empezar a meditar? Rutina es el tracker de hábitos más simple para construir una rutina diaria que sí se mantiene.

✔ MARCA TUS HÁBITOS EN UN TOQUE
Abre la app, toca tus hábitos completados y listo. La barra de progreso te muestra cuánto te falta para cerrar el día.

🔥 MANTÉN VIVA TU RACHA
Cada hábito cuenta los días seguidos que lo cumples. Las rachas te motivan a no romper la cadena y convertir pequeñas acciones en hábitos duraderos.

📊 PROGRESO SEMANAL DE UN VISTAZO
La pantalla Progreso muestra tus últimos 7 días por hábito para que identifiques patrones y mejores tu constancia.

✏️ HÁBITOS A TU MEDIDA
Crea hábitos personalizados con nombre y emoji: hidratación, lectura, ejercicio, sueño, alimentación saludable, estudio o lo que tú quieras.

🔒 100% PRIVADO
• Sin registro ni cuentas
• Sin anuncios y sin compras dentro de la app
• Sin conexión a internet: tus datos nunca salen de tu teléfono

IDEAL PARA
Estudiantes que quieren organizarse, personas que buscan bienestar y salud, y cualquiera que quiera ser más productivo con metas pequeñas y diarias.

Descarga Rutina gratis y empieza hoy tu nueva rutina de hábitos."""

checklist = [
 ("Técnico", "Target API 36 (Android 16) para apps nuevas y actualizaciones desde el 31-ago-2026", "Cumple: targetSdk = 36"),
 ("Técnico", "Formato Android App Bundle (.aab) obligatorio para apps nuevas", "Cumple"),
 ("Técnico", "Firma de apps de Play (Play App Signing) habilitada; clave de subida separada", "Cumple"),
 ("Técnico", "versionCode único e incremental en cada subida", "Cumple: GITHUB_RUN_NUMBER"),
 ("Técnico", "Tamaño de descarga razonable; R8 y reducción de recursos activos", "Cumple"),
 ("Permisos", "Solo se solicitan permisos necesarios (la app no declara ninguno peligroso)", "Cumple"),
 ("Privacidad", "URL de política de privacidad pública y accesible", "Cumple: docs/privacidad.md → GitHub Pages"),
 ("Privacidad", "Formulario Seguridad de los datos (Data safety) completo y veraz", "Cumple: no recopila ni comparte datos"),
 ("Privacidad", "Etiqueta de privacidad de Apple (App Privacy): «Datos no recopilados»", "Cumple"),
 ("Privacidad", "Sin SDK de terceros que recopilen datos (analítica, anuncios)", "Cumple"),
 ("Contenido", "Cuestionario de clasificación de contenido IARC completado", "Cumple: 3+ / E / PEGI 3"),
 ("Contenido", "Clasificación por edad de Apple respondida (sistema nuevo 4+/9+/13+/16+/18+)", "Cumple: 4+"),
 ("Contenido", "Público objetivo declarado (fuera del programa Familias)", "Cumple: 18+"),
 ("Contenido", "Declaración de anuncios: la app no contiene anuncios", "Cumple"),
 ("Ficha", "Metadatos sin palabras clave engañosas, emojis en el título ni menciones de ranking", "Cumple"),
 ("Ficha", "Capturas reales de la app, sin contenido engañoso", "Cumple"),
 ("Ficha", "Icono 512×512 PNG 32 bits y gráfico destacado 1024×500", "Cumple"),
 ("Ficha", "Datos de contacto del desarrollador (correo) visibles", "Cumple"),
 ("Cuenta", "Cuenta personal nueva: prueba cerrada con ≥ 12 testers durante 14 días antes de producción", "Pendiente: requiere 12 testers"),
 ("Cuenta", "Verificación de identidad del desarrollador en Play Console", "Pendiente: al crear la cuenta"),
 ("Distribución", "APK fuera de Play: verificación de desarrollador obligatoria en BR, ID, SG y TH desde 30-sep-2026", "Considerado: solo pruebas en MX"),
 ("Apple", "Compilado con el SDK de Xcode vigente; Revisión beta para testers externos de TestFlight", "Teórico (sin Mac)"),
]
rows = "".join(f'<tr><td>{c}</td><td>{html.escape(r)}</td><td class="{ "pend" if s.startswith(("Pend","Teór","Consid")) else "ok"}">{html.escape(s)}</td></tr>' for c, r, s in checklist)

countries = "México, Argentina, Bolivia, Chile, Colombia, Costa Rica, Ecuador, El Salvador, España, Guatemala, Honduras, Nicaragua, Panamá, Paraguay, Perú, República Dominicana, Uruguay, Venezuela, Estados Unidos y Canadá"

ks_out = """Alias name: rutina-upload
Creation date: Nov 27, 2026
Entry type: PrivateKeyEntry
Owner: CN=Rutina App, OU=Unidad IV, O=Proyecto Escolar, L=Ciudad de Mexico, ST=CDMX, C=MX
Valid from: Fri Nov 27 17:12:53 CST 2026 until: Tue Apr 14 17:12:53 CST 2054
Certificate fingerprints:
   SHA1:   C9:1F:32:40:76:94:3F:E1:1D:85:CE:E4:AC:7A:85:64:8F:51:10:DC
   SHA256: D0:67:10:3E:CA:B1:4E:64:58:18:29:6E:4D:3F:12:E4:53:7D:C9:BE:31:BB:1F:04:19:64:C3:C3:24:01:62:77
Signature algorithm name: SHA384withRSA
Subject Public Key Algorithm: 4096-bit RSA key"""

H = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>Reporte de publicación — Rutina</title>
<style>
@page{{size:A4;margin:18mm 16mm 18mm 16mm}}
:root{{--g:#1F6F5C;--a:#C98A12;--ink:#1d2421;--mut:#5f6b66;--line:#d9dfdc;--bg:#f4f7f5}}
*{{box-sizing:border-box}}body{{font-family:"DejaVu Sans",sans-serif;font-size:10pt;line-height:1.5;color:var(--ink);margin:0}}
h1{{font-size:20pt;color:var(--g);margin:0 0 4mm;page-break-before:always;border-bottom:2px solid var(--g);padding-bottom:2mm}}
h2{{font-size:13pt;margin:6mm 0 2mm;color:var(--ink)}}h3{{font-size:11pt;margin:4mm 0 1.5mm}}
p{{margin:0 0 2.5mm}}ul,ol{{margin:0 0 3mm;padding-left:6mm}}li{{margin-bottom:1mm}}
pre{{background:#1d2421;color:#e9efe9;padding:3mm 4mm;border-radius:2mm;font-family:"DejaVu Sans Mono",monospace;font-size:7.6pt;line-height:1.45;white-space:pre-wrap;word-break:break-word;margin:0 0 3mm;page-break-inside:avoid}}
code{{font-family:"DejaVu Sans Mono",monospace;font-size:8.5pt}}p code,li code,td code{{background:var(--bg);padding:0 1mm;border-radius:1mm}}
table{{width:100%;border-collapse:collapse;margin:0 0 4mm;font-size:8.8pt;page-break-inside:auto}}tr{{page-break-inside:avoid}}
th,td{{border-bottom:1px solid var(--line);padding:1.6mm 2mm;text-align:left;vertical-align:top}}th{{background:var(--bg);font-weight:600}}
.ok{{color:#137333;font-weight:600}}.pend{{color:#a05a00;font-weight:600}}
.note{{border-left:3px solid var(--a);background:#fdf6e7;padding:2.5mm 4mm;margin:0 0 4mm;font-size:9pt}}
.real{{border-left:3px solid var(--g);background:#e9f3ef;padding:2.5mm 4mm;margin:0 0 4mm;font-size:9pt}}
.cover{{height:255mm;display:flex;flex-direction:column;justify-content:space-between}}
.cover .band{{background:var(--g);color:#fff;border-radius:3mm;padding:14mm 12mm}}
.cover h0{{display:block;font-size:30pt;font-weight:700;line-height:1.15}}.cover .k{{opacity:.85;font-size:12pt;margin-top:4mm}}
.meta td{{border:0;padding:1mm 0;font-size:10pt}}.meta td:first-child{{color:var(--mut);width:45mm}}
.gal{{margin-bottom:4mm;page-break-inside:avoid}}.gl{{font-weight:600;font-size:9pt;margin-bottom:1.5mm}}
.gi{{display:flex;gap:2mm}}.gi img{{height:58mm;border:1px solid var(--line);border-radius:1mm}}
.fig{{text-align:center;margin:0 0 4mm;page-break-inside:avoid}}.fig img{{max-width:100%;border:1px solid var(--line);border-radius:1.5mm}}
.fig .c{{font-size:8.5pt;color:var(--mut);margin-top:1mm}}
.row{{display:flex;gap:5mm;align-items:flex-start}}.row>*{{flex:1}}
.box{{border:1px solid var(--line);border-radius:2mm;padding:3mm 4mm;margin-bottom:3mm;page-break-inside:avoid}}
.lbl{{font-size:8pt;color:var(--mut);text-transform:uppercase;letter-spacing:.05em}}
.big{{font-size:12pt;font-weight:600}}
.desc{{white-space:pre-wrap;font-size:8.8pt;line-height:1.45}}
.flow{{display:flex;align-items:stretch;gap:2mm;margin:2mm 0 4mm;font-size:8.3pt}}
.flow div{{flex:1;background:var(--bg);border:1px solid var(--line);border-radius:2mm;padding:2.5mm;text-align:center}}
.flow b{{display:block;color:var(--g);margin-bottom:1mm}}
.toc li{{margin-bottom:1.5mm}}
</style></head><body>

<section class="cover">
 <div class="band"><h0>Publicación simulada de una app móvil</h0><div class="k">Unidad IV · Empaquetado, firma, ficha de tienda, distribución de pruebas y CI/CD</div></div>
 <div style="display:flex;gap:10mm;align-items:center">
   <img src="{A}/graphics/play-icon-512.png" style="width:42mm;border-radius:9mm">
   <div><div style="font-size:22pt;font-weight:700">Rutina: Hábitos y Rachas</div>
   <div style="color:var(--mut)">App demo Android · Kotlin + Jetpack Compose · <code>mx.edu.unidad4.rutina</code></div></div>
 </div>
 <table class="meta">
  <tr><td>Alumno(a)</td><td>____________________________________</td></tr>
  <tr><td>Grupo / Materia</td><td>____________________________________</td></tr>
  <tr><td>Docente</td><td>____________________________________</td></tr>
  <tr><td>Fecha</td><td>27 de noviembre de 2026</td></tr>
  <tr><td>Repositorio</td><td>https://github.com/&lt;usuario&gt;/rutina</td></tr>
 </table>
 <div>
 <h2 style="margin-top:0">Contenido</h2>
 <ol class="toc"><li>Alcance y evidencias</li><li>Empaquetado Android: AAB firmado</li><li>Empaquetado iOS: IPA (proceso teórico)</li><li>Configuración de tienda: ficha completa</li><li>Pruebas de distribución</li><li>CI/CD con GitHub Actions</li><li>Lista de verificación de políticas</li><li>Referencias</li></ol>
 </div>
</section>

<h1>1. Alcance y evidencias</h1>
<p>Para esta práctica se desarrolló una <b>app demo funcional nueva</b>, <b>Rutina</b>: un registro de hábitos diarios con rachas y progreso semanal. Es una app nativa de Android escrita en Kotlin con Jetpack Compose; guarda los datos solo en el dispositivo (SharedPreferences), no usa red ni declara permisos peligrosos, lo que simplifica la ficha de privacidad y la clasificación de contenido.</p>
<table>
<tr><th>Pantalla / función</th><th>Descripción</th></tr>
<tr><td>Hoy</td><td>Lista de hábitos con casilla de verificación, racha por hábito y barra de progreso del día.</td></tr>
<tr><td>Nuevo hábito</td><td>Diálogo para crear un hábito con nombre (máx. 40 caracteres) y emoji.</td></tr>
<tr><td>Progreso</td><td>Cuadrícula de los últimos 7 días por hábito y racha actual.</td></tr>
<tr><td>Persistencia</td><td>Los datos se conservan al cerrar la app; también se pueden eliminar hábitos.</td></tr>
</table>
<h2>Qué es real y qué es simulado</h2>
<p>La actividad pide una publicación <i>simulada</i>. Para que el docente pueda evaluar con claridad, cada evidencia se marca así:</p>
<div class="real"><b>Real / ejecutado:</b> código fuente completo del proyecto; keystore de subida RSA de 4096 bits generado con <code>keytool</code> (salida en la sección 2.2); prueba de firma y verificación con <code>jarsigner</code> usando ese keystore; workflow de GitHub Actions que compila, firma, verifica y publica el AAB/APK; 25 capturas de tienda, icono adaptativo y gráfico destacado generados a partir de la interfaz de la app; política de privacidad.</div>
<div class="note"><b>Simulado / pendiente de ejecutar por el alumno:</b> las imágenes de Play Console y App Store Connect son <b>recreaciones ilustrativas</b> del flujo (llevan una marca que lo indica), porque se requiere una cuenta de desarrollador de pago (US$25 Google, US$99/año Apple). El AAB/APK se genera al hacer <code>push</code> a <code>main</code>: el workflow lo adjunta automáticamente a <b>GitHub Releases</b> (sección 6). El empaquetado iOS se documenta de forma teórica (no se cuenta con una Mac).</div>
<h2>Estructura del repositorio</h2>
{code('''rutina/
├── .github/workflows/android-release.yml   # CI/CD: AAB + APK firmados → GitHub Release
├── app/
│   ├── build.gradle.kts                     # signingConfig, targetSdk 36, R8
│   └── src/main/
│       ├── AndroidManifest.xml
│       ├── java/mx/edu/unidad4/rutina/MainActivity.kt
│       └── res/ (mipmap-anydpi-v26/ic_launcher.xml = icono adaptativo, drawable/…)
├── docs/privacidad.md                       # política de privacidad (GitHub Pages)
├── keystore/                                # .jks ignorado por Git
├── scripts/firmar_manual.sh                 # firma con jarsigner + bundletool
├── store-assets/ (screenshots/, graphics/, consola/)
├── keystore.properties.example
└── gradlew, settings.gradle.kts, build.gradle.kts''')}

<h1>2. Empaquetado Android: AAB firmado</h1>
<h2>2.1 Conceptos clave</h2>
<ul>
<li><b>Android App Bundle (.aab)</b>: formato de publicación obligatorio en Google Play para apps nuevas. Play genera a partir de él APK optimizados por dispositivo (densidad, ABI, idioma).</li>
<li><b>Clave de subida (upload key)</b>: la que genera el desarrollador para firmar el AAB que sube a Play. Si se pierde, se puede restablecer desde Play Console.</li>
<li><b>Clave de firma de la app (app signing key)</b>: la custodia Google con <b>Play App Signing</b> y con ella firma los APK que reciben los usuarios.</li>
<li>Los AAB se firman con el esquema JAR (v1), por eso se usa <code>jarsigner</code>; los APK usan los esquemas v2/v3 y se verifican con <code>apksigner</code>.</li>
</ul>
<div class="flow"><div><b>1. keytool</b>Crear keystore de subida</div><div><b>2. Gradle</b><code>bundleRelease</code> firma con signingConfig</div><div><b>3. Verificar</b>jarsigner + bundletool</div><div><b>4. Play Console</b>Subir AAB a prueba interna</div><div><b>5. Play App Signing</b>Google re-firma y distribuye</div></div>

<h2>2.2 Generación del keystore (ejecutado)</h2>
{code('''keytool -genkeypair -v \\
  -keystore keystore/rutina-upload.jks -storetype PKCS12 \\
  -alias rutina-upload -keyalg RSA -keysize 4096 -validity 10000 \\
  -dname "CN=Rutina App, OU=Unidad IV, O=Proyecto Escolar, L=Ciudad de Mexico, ST=CDMX, C=MX"

keytool -list -v -keystore keystore/rutina-upload.jks''')}
<p class="lbl">Salida real de <code>keytool -list -v</code></p>
{code(ks_out)}
<p>La validez de 10 000 días (≈ 27 años) supera el mínimo que exige Google Play (certificado válido hasta después del 22 de octubre de 2033). El keystore y sus contraseñas <b>no se suben al repositorio</b> (están en <code>.gitignore</code>); se respaldan fuera de Git y en CI se inyectan como secretos.</p>

<h2>2.3 Opción A: firma automática con Gradle (usada en el proyecto)</h2>
<p>El módulo <code>app/build.gradle.kts</code> lee las credenciales de <code>keystore.properties</code> (local) o de variables de entorno (CI):</p>
{code(gradle_sign)}
{code('''./gradlew bundleRelease     # → app/build/outputs/bundle/release/app-release.aab (firmado)
./gradlew assembleRelease   # → app/build/outputs/apk/release/app-release.apk (firmado)''')}

<h2>2.4 Opción B: Android Studio (asistente gráfico)</h2>
<ol>
<li>Menú <b>Build → Generate Signed App Bundle or APK…</b> y elegir <b>Android App Bundle</b>.</li>
<li>En <i>Key store path</i> pulsar <b>Create new…</b> (o elegir <code>rutina-upload.jks</code>), escribir contraseñas, alias y datos del certificado.</li>
<li>Seleccionar la variante <b>release</b> y pulsar <b>Create</b>. Android Studio deja el archivo en <code>app/release/app-release.aab</code> y muestra un aviso con el enlace <i>locate</i>.</li>
</ol>

<h2>2.5 Opción C: firma manual con jarsigner</h2>
<p>Útil cuando el AAB se genera sin firmar (por ejemplo, en un servidor que no tiene la clave). Script completo en <code>scripts/firmar_manual.sh</code>:</p>
{code('''# Firmar
jarsigner -verbose -sigalg SHA256withRSA -digestalg SHA-256 \\
  -keystore keystore/rutina-upload.jks dist/rutina-release.aab rutina-upload

# Verificar firma y certificado
jarsigner -verify -verbose -certs dist/rutina-release.aab''')}
<p class="lbl">Prueba real del keystore con jarsigner (sobre un JAR de prueba)</p>
{code('''$ jarsigner -sigalg SHA256withRSA -digestalg SHA-256 -keystore keystore/rutina-upload.jks prueba-firma.jar rutina-upload
jar signed.
Warning: The signer's certificate is self-signed.

$ jarsigner -verify -verbose:summary -certs prueba-firma.jar
jar verified.
This jar contains entries whose signer certificate is self-signed.
This jar contains signatures that do not include a timestamp.
The signer certificate will expire on 2054-04-14.''')}
<p>Las advertencias de <i>self-signed</i> y <i>timestamp</i> son <b>normales</b> en Android: Play no exige un certificado emitido por una autoridad certificadora; identifica al desarrollador por la huella SHA-256 de la clave de subida.</p>

<h2>2.6 Verificación con bundletool</h2>
{code('''# Valida la estructura del bundle (manifiesto, recursos, dex, configuración)
java -jar bundletool.jar validate --bundle=app-release.aab

# Inspecciona el manifiesto final (package, versionCode, targetSdk)
java -jar bundletool.jar dump manifest --bundle=app-release.aab

# Genera un APK universal firmado para instalar en el teléfono de un tester
java -jar bundletool.jar build-apks --bundle=app-release.aab --output=rutina.apks \\
  --ks=keystore/rutina-upload.jks --ks-key-alias=rutina-upload --mode=universal
java -jar bundletool.jar install-apks --apks=rutina.apks''')}
<p>Las tres verificaciones (<code>jarsigner -verify</code>, <code>bundletool validate</code> y <code>apksigner verify --print-certs</code>) se ejecutan automáticamente en el workflow de CI en cada push (sección 6), por lo que el log de GitHub Actions sirve como evidencia. La consola de Play hace una cuarta validación al subir el archivo (figura 5.2).</p>

<h1>3. Empaquetado iOS: IPA (proceso teórico)</h1>
<div class="note">No se cuenta con una Mac, así que esta sección documenta el proceso de forma teórica, conforme a la documentación oficial de Apple (enlaces en la sección 8). Rutina es Kotlin/Android; para iOS se reescribiría la interfaz en SwiftUI o se migraría a <b>Compose Multiplatform</b> (Kotlin Multiplatform), que produce un proyecto Xcode con el que se sigue exactamente este mismo flujo.</div>
<h2>3.1 Requisitos</h2>
<ul><li>Mac con la versión vigente de Xcode (Apple exige compilar con el SDK actual para enviar a App Store Connect).</li>
<li>Membresía en el <b>Apple Developer Program</b> (US$99 al año). Con una cuenta gratuita solo se puede instalar en dispositivos propios durante 7 días.</li></ul>
<h2>3.2 Identificadores, certificados y perfiles</h2>
<table>
<tr><th>Elemento</th><th>Qué es</th><th>Valor para Rutina</th></tr>
<tr><td><b>App ID</b> (Bundle ID)</td><td>Identificador único de la app registrado en <i>Certificates, Identifiers &amp; Profiles</i>. Explícito (sin comodín) si usa capacidades como notificaciones push.</td><td><code>mx.edu.unidad4.rutina</code> (explícito)</td></tr>
<tr><td><b>Certificado Apple Development</b></td><td>Firma compilaciones para depurar en dispositivos registrados.</td><td>Uno por desarrollador / Mac</td></tr>
<tr><td><b>Certificado Apple Distribution</b></td><td>Firma compilaciones para App Store, TestFlight y Ad Hoc. Se crea a partir de una CSR generada en <i>Acceso a Llaveros</i>; la clave privada vive en la Mac (se exporta como .p12 para CI).</td><td>Uno por equipo</td></tr>
<tr><td><b>Provisioning profile: Development</b></td><td>Une App ID + certificado de desarrollo + UDID de dispositivos.</td><td>Rutina Dev</td></tr>
<tr><td><b>Provisioning profile: Ad Hoc</b></td><td>Distribución directa a hasta 100 dispositivos registrados por tipo y año.</td><td>Opcional</td></tr>
<tr><td><b>Provisioning profile: App Store</b></td><td>Une App ID + certificado de distribución. Sirve para TestFlight y App Store (sin lista de dispositivos).</td><td>Rutina AppStore</td></tr>
<tr><td><b>Registro en App Store Connect</b></td><td><i>Apps → +</i>: nombre, idioma principal, Bundle ID y SKU.</td><td>SKU <code>RUTINA-U4-001</code></td></tr>
</table>
<div class="flow"><div><b>App ID</b>mx.edu.unidad4.rutina</div><div><b>+ Certificado</b>Apple Distribution (.cer + clave privada)</div><div><b>= Perfil</b>App Store provisioning profile</div><div><b>Xcode</b>Archive firmado</div><div><b>.ipa</b>Subida a App Store Connect</div></div>
<p>Con <b>Automatically manage signing</b> activado (pestaña <i>Signing &amp; Capabilities</i> del target), Xcode crea y renueva el App ID, los certificados y los perfiles automáticamente; la configuración manual se usa sobre todo en CI.</p>
<h2>3.3 Generar el IPA en Xcode</h2>
<ol>
<li>En el target: <b>General</b> → Version <code>1.0.0</code>, Build <code>1</code>; <b>Signing &amp; Capabilities</b> → Team y Bundle Identifier.</li>
<li>Seleccionar como destino <b>Any iOS Device (arm64)</b>.</li>
<li><b>Product → Archive</b>. Al terminar se abre el <b>Organizer</b> con el archivo .xcarchive.</li>
<li><b>Distribute App</b> → <b>App Store Connect</b> → <b>Upload</b> (sube y la compilación aparece en TestFlight tras procesarse), o <b>Export</b> para obtener el archivo <code>.ipa</code> localmente.</li>
</ol>
<p class="lbl">Equivalente por línea de comandos (CI)</p>
{code('''xcodebuild -scheme Rutina -configuration Release \\
  -archivePath build/Rutina.xcarchive -destination "generic/platform=iOS" archive

xcodebuild -exportArchive -archivePath build/Rutina.xcarchive \\
  -exportOptionsPlist ExportOptions.plist -exportPath build/ipa

# ExportOptions.plist (fragmento)
<key>method</key><string>app-store-connect</string>
<key>teamID</key><string>ABCDE12345</string>
<key>signingStyle</key><string>automatic</string>''')}

<h1>4. Configuración de tienda: ficha completa</h1>
<h2>4.1 Textos (optimizados para búsqueda)</h2>
<p>Palabras clave objetivo: <i>hábitos, tracker de hábitos, rutina diaria, rachas, metas, productividad, bienestar</i>. Google Play indexa el título y las descripciones; App Store indexa el nombre, el subtítulo y el campo de palabras clave (no la descripción).</p>
<div class="row">
<div class="box"><div class="lbl">Google Play · Título (24/30)</div><div class="big">Rutina: Hábitos y Rachas</div></div>
<div class="box"><div class="lbl">App Store · Nombre (24/30) · Subtítulo (29/30)</div><div class="big">Rutina: Hábitos y Rachas</div><div>Tus hábitos, simple y privado</div></div>
</div>
<div class="box"><div class="lbl">Google Play · Descripción corta (77/80)</div><div class="big" style="font-size:10.5pt">Registra hábitos diarios, mantén tus rachas y mira tu progreso. Sin anuncios.</div></div>
<div class="box"><div class="lbl">App Store · Palabras clave (95/100, separadas por comas, sin repetir el nombre)</div><code>habitos,habit tracker,metas,racha,productividad,bienestar,agua,leer,meditar,diario,rutina,salud</code></div>
<div class="box"><div class="lbl">Descripción larga ({len(long_desc)}/4000 caracteres) · Play y App Store</div><div class="desc">{html.escape(long_desc)}</div></div>
<table>
<tr><th>Campo</th><th>Valor</th></tr>
<tr><td>Categoría</td><td>Play: Productividad · App Store: Productividad (secundaria: Salud y forma física)</td></tr>
<tr><td>Etiquetas (Play)</td><td>Seguimiento de hábitos, Productividad personal, Bienestar</td></tr>
<tr><td>Correo de contacto</td><td>rutina.app.soporte@gmail.com</td></tr>
<tr><td>Política de privacidad</td><td>https://&lt;usuario&gt;.github.io/rutina/privacidad (fuente: <code>docs/privacidad.md</code>)</td></tr>
<tr><td>Novedades v1.0.0</td><td>Primera versión: registro de hábitos, rachas y progreso semanal.</td></tr>
</table>

<h2>4.2 Icono adaptativo y gráfico destacado</h2>
<div class="row">
<div class="fig"><img src="{A}/graphics/play-icon-512.png" style="height:38mm"><div class="c">Icono Play 512×512 PNG 32 bits</div></div>
<div class="fig"><img src="{A}/graphics/adaptive-foreground-432.png" style="height:38mm;background:repeating-conic-gradient(#e8e8e8 0 25%,#fff 0 50%) 0 0/16px 16px"><div class="c">Capa de primer plano (transparente)</div></div>
<div class="fig"><img src="{A}/graphics/adaptive-background-432.png" style="height:38mm"><div class="c">Capa de fondo #1F6F5C</div></div>
<div class="fig"><img src="{A}/graphics/ios-appstore-icon-1024.png" style="height:38mm"><div class="c">Icono App Store 1024×1024 sin transparencia</div></div>
</div>
<p>El icono adaptativo se define en <code>res/mipmap-anydpi-v26/ic_launcher.xml</code> con capas de fondo, primer plano y <b>monocromática</b> (iconos temáticos de Android 13+). El primer plano es un vector de 108 dp cuyo dibujo cabe en la zona segura central de 66 dp, así que no se recorta con ninguna máscara (círculo, squircle, lágrima).</p>
<div class="fig"><img src="{A}/graphics/feature-graphic-1024x500.png" style="width:120mm"><div class="c">Gráfico destacado (feature graphic) 1024×500 px</div></div>

<h2>4.3 Capturas de pantalla (5 por tamaño de dispositivo)</h2>
<p>Se generaron 25 capturas a partir de la interfaz de la app, con un texto de beneficio en la parte superior (las capturas con texto convierten mejor en la tienda). Los tamaños cumplen los requisitos de Play (lado mínimo 320 px, máximo 3840 px, proporción hasta 2:1) y los tamaños obligatorios de App Store (iPhone 6.9" e iPad 13").</p>
{gallery}

<h2>4.4 Clasificación de contenido</h2>
<div class="row">
<div>
<h3>Google Play: cuestionario IARC</h3>
<table><tr><th>Pregunta</th><th>Respuesta</th></tr>
<tr><td>Categoría</td><td>Utilidad, productividad, comunicación u otro</td></tr>
<tr><td>Violencia / sangre / miedo</td><td>No</td></tr><tr><td>Sexualidad / desnudos</td><td>No</td></tr>
<tr><td>Lenguaje soez</td><td>No</td></tr><tr><td>Drogas, alcohol, tabaco</td><td>No</td></tr>
<tr><td>Apuestas</td><td>No</td></tr><tr><td>Usuarios interactúan / UGC</td><td>No</td></tr>
<tr><td>Comparte ubicación</td><td>No</td></tr><tr><td>Compras digitales</td><td>No</td></tr>
<tr><td><b>Resultado</b></td><td><b>IARC 3+ · ESRB E · PEGI 3 · ClassInd L</b></td></tr></table>
</div>
<div>
<h3>App Store: clasificación por edad</h3>
<table><tr><th>Descriptor</th><th>Frecuencia</th></tr>
<tr><td>Violencia caricaturesca / realista</td><td>Ninguna</td></tr><tr><td>Contenido sexual o desnudos</td><td>Ninguno</td></tr>
<tr><td>Lenguaje soez / humor vulgar</td><td>Ninguno</td></tr><tr><td>Alcohol, tabaco, drogas</td><td>Ninguno</td></tr>
<tr><td>Temas médicos / de bienestar</td><td>Ninguno</td></tr><tr><td>Contenido generado por usuarios</td><td>No</td></tr>
<tr><td>Navegador web sin restricción</td><td>No</td></tr><tr><td>Controles parentales internos</td><td>No aplica</td></tr>
<tr><td><b>Resultado</b></td><td><b>4+</b></td></tr></table>
<p style="font-size:8.5pt;color:var(--mut)">Apple actualizó en 2025 su sistema a 4+, 9+, 13+, 16+ y 18+ y pidió responder las preguntas nuevas antes del 31-ene-2026.</p>
</div></div>
<h3>Otras declaraciones de «Contenido de la app» (Play)</h3>
<table><tr><th>Sección</th><th>Respuesta</th></tr>
<tr><td>Seguridad de los datos</td><td>No recopila datos · No comparte datos · (cifrado en tránsito: no aplica, sin red)</td></tr>
<tr><td>Anuncios</td><td>La app no contiene anuncios</td></tr>
<tr><td>Acceso a la app</td><td>Todas las funciones están disponibles sin restricciones (sin inicio de sesión)</td></tr>
<tr><td>Público objetivo</td><td>18 años o más (evita los requisitos del programa Familias)</td></tr>
<tr><td>App de noticias / gubernamental / financiera / de salud</td><td>No</td></tr>
</table>

<h2>4.5 Precio y distribución</h2>
<table>
<tr><th>Decisión</th><th>Valor</th><th>Justificación</th></tr>
<tr><td>Precio</td><td><b>Gratis</b>, sin compras dentro de la app ni anuncios</td><td>App escolar sin costos de servidor; no requiere perfil de pagos ni gestión fiscal. En Play una app gratuita no puede volverse de pago después.</td></tr>
<tr><td>Fase 1: pruebas</td><td>México</td><td>Testers del grupo; prueba interna y cerrada.</td></tr>
<tr><td>Fase 2: producción</td><td>{countries} (20 países)</td><td>Ficha en español (es-419 y es-ES); EE. UU. y Canadá por su población hispanohablante.</td></tr>
<tr><td>Excluidos</td><td>Brasil e Indonesia (ficha no localizada)</td><td>Se agregarían al traducir la ficha a pt-BR / id.</td></tr>
<tr><td>Dispositivos</td><td>Teléfonos y tablets Android 8.0+ (API 26); iPhone/iPad (versión iOS mínima por definir en el port)</td><td>minSdk 26 cubre la gran mayoría de dispositivos activos.</td></tr>
</table>
<p style="font-size:9pt">Alternativa de pago (no elegida): MXN $29 en México, con precios convertidos automáticamente por Play y App Store para cada país; requeriría perfil de pagos, datos fiscales y cuenta bancaria.</p>

<h1>5. Pruebas de distribución</h1>
<div class="note">Las figuras de esta sección son <b>recreaciones ilustrativas</b> del flujo real de Play Console y App Store Connect, hechas con los datos reales del proyecto (nombre de paquete, huella del certificado, versión). Al crear la cuenta de desarrollador, el alumno debe sustituirlas por capturas reales de su consola.</div>
<h2>5.1 Google Play Console: prueba interna</h2>
<ol>
<li>Crear la cuenta en <i>play.google.com/console</i> (cuota única de US$25 y verificación de identidad).</li>
<li><b>Crear app</b>: nombre, idioma, app gratuita y declaraciones (figura 5.1).</li>
<li><b>Probar y publicar → Prueba interna → Crear versión</b>: aceptar Play App Signing, subir <code>rutina-v1.0.N.aab</code> desde GitHub Releases y escribir las notas (figura 5.2).</li>
<li><b>Testers</b>: crear la lista de correo «Grupo Unidad IV» con al menos 2 compañeros, guardar y copiar el <b>vínculo para participar</b> (figura 5.3).</li>
<li>Enviar el vínculo a los testers: lo abren con su cuenta de Google, aceptan y descargan Rutina desde Play Store. La prueba interna está disponible en minutos, sin revisión completa.</li>
<li>Completar <b>Contenido de la app</b> (clasificación, seguridad de los datos, anuncios, público objetivo; figura 5.4) y la ficha principal.</li>
</ol>
<div class="fig"><img src="{A}/consola/01-play-crear-app.png" style="width:150mm"><div class="c">Figura 5.1 · Crear app en Play Console (recreación)</div></div>
<div class="fig"><img src="{A}/consola/02-play-prueba-interna-version.png" style="width:150mm"><div class="c">Figura 5.2 · Versión de prueba interna con el AAB subido y validado (recreación)</div></div>
<div class="fig"><img src="{A}/consola/03-play-testers.png" style="width:150mm"><div class="c">Figura 5.3 · Lista de testers y vínculo para participar (recreación)</div></div>
<div class="fig"><img src="{A}/consola/04-play-clasificacion-contenido.png" style="width:150mm"><div class="c">Figura 5.4 · Resultado del cuestionario IARC (recreación)</div></div>
<h2>5.2 Paso a prueba cerrada y producción</h2>
<p>Las cuentas <b>personales</b> creadas después del 13 de noviembre de 2023 deben ejecutar una <b>prueba cerrada con al menos 12 testers inscritos durante 14 días consecutivos</b> antes de poder solicitar acceso a producción (si un tester sale y vuelve a entrar, su conteo se reinicia). Plan: promover la versión 1 a la pista <i>Prueba cerrada – Alpha</i>, invitar a 12 o más compañeros, recopilar comentarios durante dos semanas y luego responder el cuestionario de acceso a producción.</p>
<h2>5.3 TestFlight (App Store Connect)</h2>
<ol>
<li>Subir la compilación desde Xcode (Organizer → Distribute App); tras procesarse aparece en <b>TestFlight → Compilaciones</b>.</li>
<li>Responder el cumplimiento de exportación (la app no usa cifrado propio: <code>ITSAppUsesNonExemptEncryption = NO</code> en Info.plist).</li>
<li><b>Testers internos</b>: hasta 100 miembros del equipo de App Store Connect, sin revisión.</li>
<li><b>Grupo externo «Clase U4»</b>: agregar los correos de 2 compañeros o crear un vínculo público (hasta 10 000 testers). La primera compilación pasa por la <b>Revisión beta de la app</b>.</li>
<li>Los testers instalan la app <b>TestFlight</b>, aceptan la invitación y prueban; cada compilación caduca a los 90 días.</li>
</ol>
<div class="fig"><img src="{A}/consola/05-testflight-grupo-externo.png" style="width:150mm"><div class="c">Figura 5.5 · Grupo externo de TestFlight con 2 testers (recreación)</div></div>
<h2>5.4 Testers invitados</h2>
<table><tr><th>#</th><th>Tester</th><th>Correo (sustituir por el real)</th><th>Plataforma</th><th>Tarea de prueba</th></tr>
<tr><td>1</td><td>Compañero(a) 1</td><td>tester1.unidad4@gmail.com</td><td>Android (prueba interna)</td><td>Crear 3 hábitos, marcarlos y revisar Progreso</td></tr>
<tr><td>2</td><td>Compañero(a) 2</td><td>tester2.unidad4@gmail.com</td><td>Android (prueba interna)</td><td>Cerrar y reabrir la app; verificar persistencia y eliminar un hábito</td></tr>
<tr><td>3</td><td>Docente (opcional)</td><td>docente.revisor@gmail.com</td><td>Android</td><td>Revisión general</td></tr></table>

<h1>6. CI/CD con GitHub Actions</h1>
<p>El workflow <code>.github/workflows/android-release.yml</code> se ejecuta en cada <b>push a <code>main</code></b> (o manualmente). Compila el AAB y el APK, los firma con el keystore restaurado desde secretos, verifica las firmas y la estructura del bundle, y crea un <b>GitHub Release</b> <code>v1.0.N</code> con los archivos adjuntos y sus sumas SHA-256. El <code>versionCode</code> se toma de <code>GITHUB_RUN_NUMBER</code>, así cada build es subible a Play.</p>
<h2>6.1 Secretos del repositorio</h2>
<table><tr><th>Secreto (Settings → Secrets and variables → Actions)</th><th>Cómo obtenerlo</th></tr>
<tr><td><code>KEYSTORE_BASE64</code></td><td><code>base64 -w0 keystore/rutina-upload.jks</code></td></tr>
<tr><td><code>KEYSTORE_PASSWORD</code> / <code>KEY_PASSWORD</code></td><td>Contraseñas del keystore (archivo local <code>keystore.properties</code>)</td></tr>
<tr><td><code>KEY_ALIAS</code></td><td><code>rutina-upload</code></td></tr></table>
<h2>6.2 Publicar el AAB/APK en GitHub Releases</h2>
{code('''git init && git add . && git commit -m "Rutina v1.0.0"
gh repo create rutina --public --source=. --push        # o crear el repo en github.com
gh secret set KEYSTORE_BASE64   < keystore/rutina-upload.jks.base64
gh secret set KEYSTORE_PASSWORD --body "<contraseña>"
gh secret set KEY_PASSWORD      --body "<contraseña>"
gh secret set KEY_ALIAS         --body "rutina-upload"
git commit --allow-empty -m "ci: disparar release" && git push   # → Actions → Release v1.0.N''')}
<h2>6.3 Workflow completo</h2>
{code(workflow).replace("<pre>","<pre style=\"page-break-inside:auto\">")}
<p><b>Alternativa con Codemagic:</b> conectar el repositorio, subir el keystore en <i>Code signing identities</i>, y en el flujo Android elegir <i>Build format: Android App Bundle</i>, disparador <i>push a main</i> y publicación en Google Play (pista interna) con una cuenta de servicio.</p>

<h1>7. Lista de verificación de políticas de la tienda</h1>
<p>Revisada contra las Políticas del Programa para Desarrolladores de Google Play, los requisitos de nivel de API objetivo y las App Review Guidelines de Apple vigentes a noviembre de 2026.</p>
<table><tr><th style="width:18%">Área</th><th>Requisito</th><th style="width:26%">Estado</th></tr>{rows}</table>
<h2>Conclusión</h2>
<p>Rutina queda lista para distribuirse en una pista de prueba de Google Play: el proyecto apunta a API 36, se empaqueta como AAB firmado con una clave de subida RSA de 4096 bits protegida fuera del repositorio, y cada push a <code>main</code> produce automáticamente un AAB/APK verificado en GitHub Releases. La ficha de tienda, las capturas, los gráficos y las declaraciones de contenido y privacidad están completos y son consistentes con el comportamiento real de la app (sin datos, sin anuncios, sin permisos). Los únicos pasos pendientes dependen de cuentas de pago: crear la cuenta de Play Console para ejecutar la prueba interna real (y la prueba cerrada de 12 testers × 14 días antes de producción), y, para iOS, una Mac y la membresía del Apple Developer Program.</p>

<h1>8. Referencias</h1>
<ul style="font-size:9pt">
<li>Android Developers. <i>Sign your app</i>. https://developer.android.com/studio/publish/app-signing</li>
<li>Android Developers. <i>bundletool</i>. https://developer.android.com/tools/bundletool</li>
<li>Android Developers. <i>Adaptive icons</i>. https://developer.android.com/develop/ui/views/launch/icon_design_adaptive</li>
<li>Android Developers. <i>Meet Google Play's target API level requirement</i>. https://developer.android.com/google/play/requirements/target-sdk</li>
<li>Google Play Console Help. <i>App testing requirements for new personal developer accounts</i>. https://support.google.com/googleplay/android-developer/answer/14151465</li>
<li>Google Play Console Help. <i>Set up an open, closed, or internal test</i>. https://support.google.com/googleplay/android-developer/answer/9845334</li>
<li>Google Play Console Help. <i>Add preview assets to showcase your app</i>. https://support.google.com/googleplay/android-developer/answer/9866151</li>
<li>Google Play Console Help. <i>Content ratings</i>. https://support.google.com/googleplay/android-developer/answer/9898843</li>
<li>Android Developer Console Help. <i>Understanding Android developer verification</i>. https://support.google.com/android-developer-console/answer/16561738</li>
<li>Apple Developer. <i>Distributing your app for beta testing and releases</i>. https://developer.apple.com/documentation/xcode/distributing-your-app-for-beta-testing-and-releases</li>
<li>Apple Developer. <i>Certificates, Identifiers &amp; Profiles</i> (Account Help). https://developer.apple.com/help/account/</li>
<li>Apple Developer. <i>TestFlight overview</i>. https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview</li>
<li>Apple Developer. <i>Screenshot specifications</i>. https://developer.apple.com/help/app-store-connect/reference/screenshot-specifications</li>
<li>Apple Developer News. <i>Age Rating Updates</i> (24-jul-2025). https://developer.apple.com/news/upcoming-requirements?id=07242025a</li>
<li>GitHub Docs. <i>Using secrets in GitHub Actions</i>. https://docs.github.com/actions/security-guides/using-secrets-in-github-actions</li>
</ul>
</body></html>"""
open(os.path.join(ROOT, "docs/reporte.html"), "w", encoding="utf-8").write(H)
print("ok", len(long_desc))
