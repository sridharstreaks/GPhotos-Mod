#!/usr/bin/env bash
# Ephemeral Android runner. No release credentials, account, contacts or photos.
set -euo pipefail
pkg=app.morphe.android.apps.photos
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
tools="$ANDROID_HOME/build-tools/37.0.0"
tmp=$(mktemp -d)
trap 'adb emu kill >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
export TEST_PASS=$(openssl rand -hex 24)
keytool -genkeypair -alias test -keyalg RSA -keysize 2048 -validity 1 -dname "CN=Disposable test" \
  -keystore "$tmp/test.p12" -storetype PKCS12 -storepass:env TEST_PASS
"$tools/apksigner" sign --ks "$tmp/test.p12" --ks-pass env:TEST_PASS --out "$tmp/test.apk" aligned.apk
unset TEST_PASS
rm -f "$tmp/test.p12"
"$tools/apksigner" verify "$tmp/test.apk"
image='system-images;android-35;default;x86_64'
sdkmanager --install 'emulator' "$image" > "$tmp/sdk.log" || { tail -20 "$tmp/sdk.log"; exit 1; }
echo no | avdmanager create avd -n photos -k "$image" --force
sudo setfacl -m "u:$(id -un):rw" /dev/kvm
emulator -avd photos -no-window -no-audio -no-snapshot -no-boot-anim -gpu swiftshader_indirect -memory 3072 -partition-size 4096 >"$tmp/boot.log" 2>&1 &
timeout 270 bash -c 'until [[ $(adb shell getprop sys.boot_completed 2>/dev/null | tr -d "\r") == 1 ]]; do sleep 3; done' || { tail -25 "$tmp/boot.log"; exit 1; }
adb shell input keyevent 82
adb install "$tmp/test.apk"
adb shell pm path "$pkg"
adb logcat -c
adb shell am start -W -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p "$pkg" | tee "$tmp/start"
grep -q 'Status: ok' "$tmp/start"
sleep 18
adb logcat -b crash -d > "$tmp/crash"
if grep -Fq "$pkg" "$tmp/crash"; then
  head -30 "$tmp/crash"
  exit 1
fi
adb shell dumpsys activity activities | grep -E 'mResumedActivity|topResumedActivity' | head -4 || true
adb shell pidof "$pkg"
echo 'Android 15 installation and launcher smoke test passed without sign-in.' >> "$GITHUB_STEP_SUMMARY"
