#!/usr/bin/env bash
set -euo pipefail
umask 077
: "${TOOLS:?Set TOOLS to your Android SDK build-tools directory}"
src=${1:?Usage: sign-local.sh aligned.apk key.p12 [alias]}
ks=${2:?Specify an existing keystore}
alias_name=${3:-gphotosmod}
scripts=$(cd "$(dirname "$0")" && pwd)
[[ -f "$src" && -f "$ks" ]] || { echo "Missing APK or keystore" >&2; exit 1; }
expected=${APK_SHA256:-}
if [[ -z "$expected" ]]; then
  read -rp 'Paste aligned.apk SHA-256 from the successful main run summary: ' expected
fi
[[ "$expected" =~ ^[0-9a-f]{64}$ ]] || { echo "Invalid SHA-256" >&2; exit 1; }
python3 - "$src" "$expected" <<'CHECK'
import hashlib, sys
with open(sys.argv[1], 'rb') as apk:
    digest = hashlib.sha256()
    for chunk in iter(lambda: apk.read(1024 * 1024), b''):
        digest.update(chunk)
if digest.hexdigest() != sys.argv[2]:
    raise SystemExit("APK checksum mismatch")
CHECK
version=$(python3 "$scripts/verify.py" "$src" unsigned)
"$TOOLS/zipalign" -c -P 16 4 "$src"
out="streaks-gphotos-v$version.apk"
[[ ! -e "$out" ]] || { echo "Refusing to overwrite $out" >&2; exit 1; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
"$TOOLS/apksigner" sign --ks "$ks" --ks-key-alias "$alias_name" --out "$tmp/app.apk" "$src"
[[ "$(python3 "$scripts/verify.py" "$tmp/app.apk" signed)" == "$version" ]]
"$TOOLS/zipalign" -c -P 16 4 "$tmp/app.apk"
mv "$tmp/app.apk" "$out"
echo "Verified $out"
