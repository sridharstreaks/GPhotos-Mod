# streaks-gphotos

Unofficial personal Android build. The launcher name is **streaks-gphotos**. The package `app.morphe.android.apps.photos` can coexist with Google's `com.google.android.apps.photos`. The build keeps the blue and teal artwork at [.github/icons/icon.png](.github/icons/icon.png) for standard, round and adaptive launcher resources. Android themed icons use the patch bundle's monochrome design.

## Weekly builds

[Actions](../../actions/workflows/build_and_patch.yml) runs Sundays at 06:47 IST (01:17 UTC), on build changes to main, or manually. Each run rebuilds the pinned version. Configuring a permanent signing key enables signed artifacts with 14-day retention. Only a missing release tag triggers publication. Existing releases remain unchanged. The former original-package variant and custom updater overlay are inactive. Check [Releases](../../releases) for updates.

| Input | Selected version |
| --- | --- |
| [Photos universal nodpi APK](https://www.apkmirror.com/apk/google-inc/photos/google-photos-8-3-0-1032258758-release/google-photos-8-3-0-1032258758-3-android-apk-download/) | 8.3.0.1032258758 |
| [kasimeka patches](https://github.com/kasimeka/morphe-patches/releases/tag/v1.2.1) | 1.2.1 |
| [Morphe Desktop](https://github.com/MorpheApp/morphe-desktop/releases/tag/v2.7.0) | 2.7.0 |

The supported version is fixed until pins are reviewed. For a newer Photos version choose **Run workflow** and enable **trial**. This forces compatibility for an unsigned test artifact only. If the catalog fails, supply a direct HTTPS APKMirror download URL. In normal mode the base file must still match the pinned hash. Update the version, download page and SHA-256 together after reviewing compatibility. Check the patch bundle and CLI release hashes against the workflow when updating them.

## Signing and installation

### Keep the key on your own computer

When no signing secrets are set, Actions uploads the unsigned build for seven days, tests signing with a disposable key on an isolated runner and discards the test signature. No release is published. For local signing, download the unsigned artifact from the successful main run, extract `aligned.apk` and compare its SHA-256 with the run summary. Use a trusted checkout of this repository, Bash, Python 3, a JDK and Android SDK Build Tools 37.0.0.

```bash
export TOOLS="$ANDROID_HOME/build-tools/37.0.0"
bash .github/scripts/sign-local.sh /path/to/aligned.apk /private/path/photos.p12 gphotosmod
```

Use your original keystore and alias for updates. For a first install only, you can create a new key with `keytool -genkeypair -storetype PKCS12 -keystore "$HOME/photos.p12" -alias gphotosmod -keyalg RSA -keysize 3072 -validity 10000`. Keep the key outside your checkout. Back it up securely. The helper prompts for the password and prints the verified signing certificate. Avoid sharing the key or password.

### Optional automatic signed releases

Protect the main branch and restrict repository write access before adding signing secrets. Anyone who can modify a workflow that receives those secrets could access the signing key. Consider a deployment environment with branch restrictions and required approval if you want manual review before signing.

Use the existing release key in Settings → Secrets and variables → Actions. Keep a secure offline copy. Never commit a keystore or send credentials in issues.

| Secret | Value |
| --- | --- |
| KEYSTORE_BASE64 | Base64 of the persistent keystore |
| KEYSTORE_PASS | Keystore password |
| KEYSTORE_ALIAS | Existing key alias, defaults to gphotosmod |
| KEY_PASS | Private key password, defaults to the store password |

The signing job uses a separate runner and requires a persistent key. Android updates need the same signing identity. If an older build used a disposable key, preserve local data before considering a reinstall. Verify the APK with `sha256sum -c SHA256SUMS` and compare `apksigner verify --print-certs` with a trusted previous build.

Before signing, the workflow compares the manifest, platform permissions and native libraries with the pinned Google APK. An Android 15 emulator with [GmsCore v0.3.13.2.250932](https://github.com/ReVanced/GmsCore/releases/tag/v0.3.13.2.250932) pinned by SHA-256 tests installation and launch without credentials or personal files. This does not test authentication, uploads, quota or the safety of the data sent by the app. A fresh test key is discarded after the test.

The build removes all-files access and package installation requests. Bulk file operations may be limited. Update via GitHub Releases. Use a compatible GmsCore installation for sign-in. Test alongside stock Photos with a noncritical account and a small backed-up photo set. Check launch, sign-in, local access, uploads, restore and update installation. The workflow explicitly selects Unlimited backup, GmsCore support and Custom branding. The storage toolkit and theme are excluded. The backup patch changes the reported device identity. Google controls quota and eligibility. An APK build cannot establish whether an upload counts toward storage. Account behavior and storage policies can change. Keep independent backups before using any offload or duplicate removal functions. The workflow checks file identity and integrity. It cannot establish that third-party code is safe for personal photos.

## Maintenance

The hash lock targets Linux x86-64 with Python 3.12. Run `python -m pip install --require-hashes -r requirements.txt` in a matching virtual environment, then `python -m unittest discover -s .github/scripts` from the project root. Tests use synthetic APK resources. Android SDK build tools, Java 21 and Chromium are used in CI.

The previous schedule stopped when curl treated an absent release as fatal. The release check now accepts 404 as new and 200 as existing. Other responses fail closed. Only the release job has write access. Review any changes to main and protect workflow files since they control signing.
