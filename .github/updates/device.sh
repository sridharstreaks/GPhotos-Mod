#!/usr/bin/env bash
set -euo pipefail
# Run inside the same disposable emulator session as the launcher check.
source "$SCRIPTS/smoke.sh"
adb shell dumpsys account > "$tmp/accounts"
grep -Fq 'app.revanced.android.gms' "$tmp/accounts" || {
  echo "::error::Android did not register the expected account authenticator"
  exit 1
}
echo "ReVanced GmsCore account authenticator registered on API $API_LEVEL. No credentials entered." >> "$GITHUB_STEP_SUMMARY"
