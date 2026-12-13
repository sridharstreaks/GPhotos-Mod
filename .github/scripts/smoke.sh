#!/usr/bin/env bash
# Ephemeral Android runner. No release credentials, account, contacts or photos.
set -euo pipefail
pkg=app.morphe.android.apps.photos
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
tools="$ANDROID_HOME/build-tools/37.0.0"
tmp=$(mktemp -d)
cleanup() {
  if [[ -n "${pid:-}" ]]; then
    adb emu kill >/dev/null 2>&1 || true
    for attempt in {1..20}; do
      kill -0 "$pid" 2>/dev/null || break
      sleep 1
    done
    kill "$pid" 2>/dev/null || true
    wait "$pid" 2>/dev/null || true
  fi
  if [[ -n "${started:-}" && -s "$tmp/emulator.pcap" ]]; then
    if ! tcpdump -nn -tt -r "$tmp/emulator.pcap" 'ip or ip6' |
        awk -v start="$started" '$1 >= start || $1 < 1000000000' | python3 "$SCRIPTS/dns_report.py"; then
      echo "::warning::DNS report incomplete. Review the emulator log."
    fi
  elif [[ -n "${started:-}" ]]; then
    echo "::warning::Emulator network capture unavailable."
  fi
  rm -rf "$tmp"
}
trap cleanup EXIT
api=${API_LEVEL:-35}
case "$api" in
  35) android=15 ;;
  36) android=16 ;;
  37) android=17 ;;
  *) echo "Unsupported API $api"; exit 1 ;;
esac
if [[ -n "${SIGNED_APK:-}" ]]; then
  apk=$SIGNED_APK
  sha256sum -c SHA256SUMS
  "$tools/apksigner" verify --print-certs "$apk" > "$tmp/signer.txt"
  diff -u SIGNER.txt "$tmp/signer.txt"
  grep 'certificate SHA-256 digest:' "$tmp/signer.txt"
  sha256sum "$apk"
else
  apk="$tmp/test.apk"
  export TEST_PASS=$(openssl rand -hex 24)
  keytool -genkeypair -alias test -keyalg RSA -keysize 2048 -validity 1 -dname "CN=Disposable test" \
    -keystore "$tmp/test.p12" -storetype PKCS12 -storepass:env TEST_PASS
  "$tools/apksigner" sign --ks "$tmp/test.p12" --ks-pass env:TEST_PASS --out "$tmp/test.apk" aligned.apk
  unset TEST_PASS
  rm -f "$tmp/test.p12"
  "$tools/apksigner" verify "$tmp/test.apk"
fi
sdkmanager --list > "$tmp/packages"
image=''
for flavor in default google_apis; do
  for level in "$api" "$api.0"; do
    candidate="system-images;android-$level;$flavor;x86_64"
    if awk '{print $1}' "$tmp/packages" | grep -Fx "$candidate" >/dev/null; then
      image=$candidate
      break 2
    fi
  done
done
if [[ -z "$image" ]]; then
  grep "system-images;android-$api" "$tmp/packages" || true
  echo "Missing Android $android x86_64 image"
  exit 1
fi
echo "Installing $image"
sdkmanager --install 'emulator' "$image" > "$tmp/sdk.log" || { tail -20 "$tmp/sdk.log"; exit 1; }
export ANDROID_AVD_HOME="$tmp/avd"
mkdir -p "$ANDROID_AVD_HOME"
echo no | avdmanager create avd -n photos -k "$image" --force -p "$ANDROID_AVD_HOME/photos.avd"
printf 'avd.ini.encoding=UTF-8\npath=%s/photos.avd\ntarget=android-%s\n' "$ANDROID_AVD_HOME" "$api" > "$ANDROID_AVD_HOME/photos.ini"
test -s "$ANDROID_AVD_HOME/photos.avd/config.ini"
emulator -list-avds
sudo setfacl -m "u:$(id -un):rw" /dev/kvm
emulator -avd photos -tcpdump "$tmp/emulator.pcap" -no-window -no-audio -no-snapshot -no-boot-anim -gpu swiftshader_indirect -memory 3072 -partition-size 4096 >"$tmp/boot.log" 2>&1 &
pid=$!
for attempt in {1..90}; do
  kill -0 "$pid" 2>/dev/null || { tail -35 "$tmp/boot.log"; exit 1; }
  if [[ $(adb shell getprop sys.boot_completed 2>/dev/null | tr -d "\r") == 1 ]]; then break; fi
  sleep 3
done
[[ $(adb shell getprop sys.boot_completed | tr -d "\r") == 1 ]] || { tail -35 "$tmp/boot.log"; exit 1; }
actual_api=$(adb shell getprop ro.build.version.sdk | tr -d '\r')
actual_release=$(adb shell getprop ro.build.version.release | tr -d '\r')
echo "Booted Android $actual_release (API $actual_api)"
[[ "$actual_api" == "$api" && "$actual_release" == "$android" ]]
adb shell input keyevent 82
curl -fsSL --retry 3 --proto '=https' -o "$tmp/gms.apk" \
  https://github.com/ReVanced/GmsCore/releases/download/v0.3.13.2.250932/app.revanced.android.gms-250932004-signed.apk
echo "62119f040d629a9cd3225f280649a464936730c6466cafb5b9dd5ded14269a65  $tmp/gms.apk" | sha256sum -c
"$tools/apksigner" verify "$tmp/gms.apk"
adb install "$tmp/gms.apk"
adb shell pm path app.revanced.android.gms
if [[ -n "${PREVIOUS:-}" ]]; then
  adb install previous.apk
  adb shell pm path "$pkg"
  adb install -r "$apk"
  echo "Android accepted the in-place upgrade from $PREVIOUS." >> "$GITHUB_STEP_SUMMARY"
else
  adb install "$apk"
fi
adb shell pm path "$pkg"
uid=$(adb shell pm list packages -U "$pkg" | sed -n 's/.*uid:\([0-9]*\).*/\1/p' | head -1)
# Report anonymous destination metadata. Relative clocks include boot. Discard the temporary emulator capture.
if ! command -v tcpdump >/dev/null; then
  sudo apt-get update -qq
  sudo apt-get install -y -qq tcpdump
fi
started=$(date +%s)
adb logcat -c
adb shell am start -W -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p "$pkg" | tee "$tmp/start"
grep -q 'Status: ok' "$tmp/start"
grep -Fq "Activity: $pkg/" "$tmp/start" || { echo "Launcher left Photos"; exit 1; }
sleep 18
adb logcat -b crash -d > "$tmp/crash"
if grep -Fq "$pkg" "$tmp/crash"; then
  head -30 "$tmp/crash"
  exit 1
fi
adb shell dumpsys activity activities > "$tmp/activities"
grep -E 'mResumedActivity|topResumedActivity' "$tmp/activities" | tee "$tmp/foreground"
if ! grep -Fq "$pkg/" "$tmp/foreground"; then
  # Android overlays its own first-run permission prompt. Do not grant it.
  grep -Fq 'com.android.permissioncontroller/.permission.ui.GrantPermissionsActivity' "$tmp/foreground"
  grep -Fq "$pkg/" "$tmp/activities"
  echo "The Android permission prompt is visible. No grants made." >> "$GITHUB_STEP_SUMMARY"
fi
adb shell pidof "$pkg"
# Collect only the test app's aggregate UID counters on this fresh emulator.
if [[ "$uid" =~ ^[0-9]+$ ]]; then
  adb shell dumpsys netstats --poll >/dev/null || true
  adb shell dumpsys netstats detail > "$tmp/netstats" || true
  awk -v uid="$uid" '/uid=/ {match_uid = index($0, "uid=" uid " ") > 0}
    match_uid && /rb=|rxBytes=/ {print substr($0,1,180)}' "$tmp/netstats" | head -10 || true
fi
echo "Android $android (API $actual_api) installation and launcher smoke test passed without sign-in." >> "$GITHUB_STEP_SUMMARY"
