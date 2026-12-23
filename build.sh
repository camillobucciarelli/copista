#!/bin/bash
# Compila una variante di Copista, firmata ad hoc con i suoi entitlement (quindi in sandbox):
#   store  Mac App Store, senza Sparkle (predefinita: non scarica nulla e non si aggiorna da sola)
#   site   DMG, con Sparkle; macOS 12+, perché Sparkle non supporta più macOS 11
# Uso: [BUILD=N] ./build.sh [store|site]   (BUILD sostituisce CFBundleVersion)
# Requisito: Xcode Command Line Tools (xcode-select --install)
set -euo pipefail
cd "$(dirname "$0")"

VARIANT=${1:-store}
# I percorsi sono quelli del contratto di officina per macos.yml.
APP=build/macos/Build/Products/Release/Copista.app
MIN=12.0
SPARKLE=build/macos/SourcePackages/artifacts/sparkle/Sparkle
FLAGS=(-D SITE -F "$SPARKLE/Sparkle.xcframework/macos-arm64_x86_64" -framework Sparkle
  -Xlinker -rpath -Xlinker @executable_path/../Frameworks)
case "$VARIANT" in
  site) ;;
  store) APP=build/macos/Build/Products/Release-store/Copista.app MIN=11.0 FLAGS=() ;;
  *) echo "Variante «$VARIANT» sconosciuta: usa store o site." >&2; exit 1 ;;
esac

T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
if [ "$VARIANT" = site ]; then
  # L'archivio e lo sha256 sono quelli di Package.swift di Sparkle. In bin/ ci sono gli strumenti per l'appcast.
  curl -fsSL --retry 3 -o "$T/sparkle.zip" \
    https://github.com/sparkle-project/Sparkle/releases/download/2.11.1/Sparkle-for-Swift-Package-Manager.zip
  echo "a2117a9371eae8058cee212525e16c0613b553ab068e66e70642e3b0a3ef9628  $T/sparkle.zip" | shasum -a 256 -c -
  rm -rf "$SPARKLE"
  ditto -x -k "$T/sparkle.zip" "$SPARKLE"
fi

rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
# ponytail: universal = due compilazioni (arm64 + x86_64) unite con lipo
for A in arm64 x86_64; do
  # ${FLAGS[@]+...}: con `set -u` il bash 3.2 di macOS rifiuta un array vuoto.
  swiftc -O -warnings-as-errors -swift-version 5 -target "$A-apple-macos$MIN" ${FLAGS[@]+"${FLAGS[@]}"} \
    Sources/*.swift -o "$T/Copista-$A"
done
lipo -create "$T"/Copista-* -output "$APP/Contents/MacOS/Copista"
cp AppIcon.icns "$APP/Contents/Resources/"
cp -R Resources/*.lproj "$APP/Contents/Resources/"

PLIST=$APP/Contents/Info.plist
cp Info.plist "$PLIST"
set_plist() { /usr/libexec/PlistBuddy -c "$1" "$PLIST"; }
set_plist "Set :LSMinimumSystemVersion $MIN"
[ -z "${BUILD:-}" ] || set_plist "Set :CFBundleVersion $BUILD"
if [ "$VARIANT" = site ]; then
  # Chi usava lo zip delle versioni fino alla 1.2.0, fuori dalla sandbox, ritrova lo Storico nel container.
  cp container-migration.plist "$APP/Contents/Resources/"
  cp "$SPARKLE/LICENSE" "$APP/Contents/Resources/Sparkle-LICENSE.txt"
  mkdir "$APP/Contents/Frameworks"
  ditto "$SPARKLE/Sparkle.xcframework/macos-arm64_x86_64/Sparkle.framework" "$APP/Contents/Frameworks/Sparkle.framework"
else
  for K in $(plutil -convert xml1 -o - "$PLIST" | sed -n 's/^\t<key>\(SU.*\)<\/key>$/\1/p'); do set_plist "Delete :$K"; done
fi

xattr -cr "$APP"
codesign --force --sign - --entitlements "Copista-$VARIANT.entitlements" "$APP"

echo "Fatto: $APP"
echo "Avvio: open $APP"
