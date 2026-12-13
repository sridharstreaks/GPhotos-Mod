#!/usr/bin/env bash
set -euo pipefail
umask 077
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
out="streaks-gphotos-v$VERSION.apk"
publish=true
if [[ -n "$KEYSTORE_BASE64" || -n "$KEYSTORE_PASS" ]]; then
  if [[ -n "$STREAKS_SIGNING_KEY" || -z "$KEYSTORE_BASE64" || -z "$KEYSTORE_PASS" ]]; then
    echo "::error::Use only one complete signing identity. Check the signing secrets."
    exit 1
  fi
  printf '%s' "$KEYSTORE_BASE64" | base64 --decode > "$tmp/key"
  unset KEYSTORE_BASE64
  export KEY_PASS="${KEY_PASS:-$KEYSTORE_PASS}"
  "$TOOLS/apksigner" sign --ks "$tmp/key" --ks-pass env:KEYSTORE_PASS --key-pass env:KEY_PASS \
    --ks-key-alias "${KEYSTORE_ALIAS:-gphotosmod}" --out "$out" aligned.apk
  unset KEYSTORE_PASS KEY_PASS KEYSTORE_ALIAS
else
  if [[ -z "$STREAKS_SIGNING_KEY" ]]; then
    echo "::warning::No release identity. Testing with a disposable key and retaining only the unsigned build."
    echo "Unsigned only. Configure STREAKS_SIGNING_KEY for automatic signed releases." >> "$GITHUB_STEP_SUMMARY"
    publish=false
    out="$tmp/test.apk"
    STREAKS_SIGNING_KEY=$(openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 2>/dev/null |
      openssl pkcs8 -topk8 -nocrypt -outform DER | openssl base64 -A)
    export STREAKS_SIGNING_KEY
  fi
  expected=$(/usr/bin/python3 -I "$SCRIPTS/signing_identity.py" "$tmp")
  unset STREAKS_SIGNING_KEY
  "$TOOLS/apksigner" sign --key "$tmp/signer.pk8" --cert "$tmp/signer.der" --out "$out" aligned.apk
  rm -f "$tmp/signer.pk8"
  [[ "$(sha256sum "$tmp/signer.der" | cut -d' ' -f1)" == "$expected" ]]
  "$TOOLS/apksigner" verify --print-certs "$out" | grep -F "certificate SHA-256 digest: $expected" >/dev/null
fi
rm -f "$tmp/key"
mode=signed
if [[ "$publish" == true ]]; then mode=release; fi
[[ "$(python3 "$SCRIPTS/verify.py" "$out" "$mode")" == "$VERSION" ]]
"$TOOLS/zipalign" -c -P 16 4 "$out"
if [[ "$publish" == true ]]; then
  sha256sum "$out" > SHA256SUMS
  "$TOOLS/apksigner" verify --print-certs "$out" > SIGNER.txt
  echo "signed=true" >> "$GITHUB_OUTPUT"
fi
