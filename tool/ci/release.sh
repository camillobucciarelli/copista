#!/bin/bash
# Passo di compilazione di macos.yml di officina, al posto di `flutter build macos`.
# Contratto: https://github.com/camillobucciarelli/officina#contratto-dellapp
# Uso: BUILD=N tool/ci/release.sh macos <site|store>
set -euo pipefail
[ "${1:-}" = macos ] || { echo "::error::Piattaforma «${1:-}» sconosciuta: solo macos." >&2; exit 1; }
BUILD=${BUILD:?} exec "$(dirname "$0")/../../build.sh" "${2:?uso: release.sh macos <site|store>}"
