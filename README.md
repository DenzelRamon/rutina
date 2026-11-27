# Rutina — Hábitos diarios (app demo Unidad IV)

App Android (Kotlin + Jetpack Compose) para registrar hábitos diarios y rachas.
Sin red, sin cuentas, sin anuncios: todos los datos viven en el dispositivo.

## Compilar localmente (Android Studio Ladybug+ o JDK 17 + Android SDK 36)
```bash
cp keystore.properties.example keystore.properties   # y rellenar
./gradlew bundleRelease      # AAB firmado → app/build/outputs/bundle/release/
./gradlew assembleRelease    # APK firmado → app/build/outputs/apk/release/
```

## CI/CD
`.github/workflows/android-release.yml` compila, firma, verifica (jarsigner + bundletool + apksigner)
y publica un **GitHub Release** con el `.aab` y el `.apk` en cada push a `main`.

Secretos requeridos en *Settings → Secrets and variables → Actions*:

| Secreto | Valor |
|---|---|
| `KEYSTORE_BASE64` | `base64 -w0 keystore/rutina-upload.jks` |
| `KEYSTORE_PASSWORD` | contraseña del almacén |
| `KEY_ALIAS` | `rutina-upload` |
| `KEY_PASSWORD` | contraseña de la clave |
