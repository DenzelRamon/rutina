#!/usr/bin/env bash
# Firma y verificación MANUAL de un AAB (alternativa a signingConfig de Gradle).
# Requisitos: JDK 17+ (keytool, jarsigner) y bundletool.jar en esta carpeta.
set -euo pipefail
KS=keystore/rutina-upload.jks
ALIAS=rutina-upload
AAB_IN=app/build/outputs/bundle/release/app-release-unsigned.aab
AAB_OUT=dist/rutina-release.aab
mkdir -p dist

# 1) (Solo la primera vez) crear el keystore de subida
# keytool -genkeypair -v -keystore $KS -storetype PKCS12 -alias $ALIAS \
#   -keyalg RSA -keysize 4096 -validity 10000

# 2) Compilar el bundle sin firmar (quitar signingConfig del buildType release)
./gradlew bundleRelease

# 3) Firmar con jarsigner (los AAB se firman con esquema JAR v1)
cp "$AAB_IN" "$AAB_OUT"
jarsigner -verbose -sigalg SHA256withRSA -digestalg SHA-256 \
  -keystore "$KS" "$AAB_OUT" "$ALIAS"

# 4) Verificar firma
jarsigner -verify -verbose -certs "$AAB_OUT"

# 5) Validar estructura y generar APKs de prueba con bundletool
java -jar bundletool.jar validate --bundle="$AAB_OUT"
java -jar bundletool.jar build-apks --bundle="$AAB_OUT" --output=dist/rutina.apks \
  --ks="$KS" --ks-key-alias="$ALIAS" --mode=universal
# Instalar en un dispositivo conectado por USB:
# java -jar bundletool.jar install-apks --apks=dist/rutina.apks
