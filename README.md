# streaks-gphotos

[Weekly build](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml) · [Security and recovery](SECURITY.md) · [CodeQL](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/codeql.yml) · [Source comparison](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/source-check.yml)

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

### One-time setup for a new anonymous signing identity

Only use this for a new installation or if the previous key is unavailable. If you have an existing release keystore, use the keystore method below instead. Protect the main branch and review who can edit workflows before adding a signing key.

1. Download [signing-setup.html](signing-setup.html) as a file and open it locally in a browser with Web Crypto support. It works offline and contains no external scripts.
2. Generate once. Save the private key in a password manager before closing the page. Never share it or put it in an issue, chat, commit or workflow input.
3. Add a [repository Actions secret](https://github.com/sridharstreaks/GPhotos-Mod/settings/secrets/actions/new) named `STREAKS_SIGNING_KEY` with the copied value. Do not configure both signing methods.
4. Clear the clipboard and run [Weekly streaks-gphotos](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml) on main. Leave trial off. Save the signer certificate fingerprint from SIGNER.txt with your backup.

The secret is a base64 PKCS#8 RSA private key. The signing job uses it to produce a stable X.509 certificate named streaks-gphotos without personal details. The repository and publication history remain public. Keep the same private key and certificate construction for future updates. GitHub does not let you retrieve the secret later.

### Optional Morphe features

Weekly releases keep the backup, GmsCore support and branding patches. For a build with Storage toolkit, AMOLED dark theme and Timeline folder filter, enable **extras** in Run workflow. The resulting artifact shares the package and signing identity and replaces the standard variant when installed. The next standard installation omits those extras. Extras builds do not replace public releases. Automatic backup profile selection uses Pixel XL for Original quality and Pixel 5 for Storage saver. Account quota is controlled by Google. The storage toolkit can move files and trash originals. Keep independent backups. Android permission restrictions still apply.

### Keep the key on your own computer

When no signing secrets are set, Actions uploads the unsigned build for seven days, tests signing with a disposable key on an isolated runner and discards the test signature. No release is published. For local signing, download the unsigned artifact from the successful main run, extract `aligned.apk` and compare its SHA-256 with the run summary. Use a trusted checkout of this repository, Bash, Python 3, a JDK and Android SDK Build Tools 37.0.0.

```bash
export TOOLS="$ANDROID_HOME/build-tools/37.0.0"
bash .github/scripts/sign-local.sh /path/to/aligned.apk /private/path/photos.p12 gphotosmod
```

Use your original keystore and alias for updates. For a first install only, you can create a new key with `keytool -genkeypair -storetype PKCS12 -keystore "$HOME/photos.p12" -alias gphotosmod -keyalg RSA -keysize 3072 -validity 10000`. Keep the key outside your checkout. Back it up securely. The helper prompts for the password and prints the verified signing certificate. Avoid sharing the key or password.

### Automatic signing with a pre-existing keystore

Protect the main branch and restrict repository write access before adding signing secrets. Anyone who can modify a workflow that receives those secrets could access the signing key. Consider a deployment environment with branch restrictions and required approval if you want manual review before signing.

Use the existing release key in Settings → Secrets and variables → Actions. Keep a secure offline copy. Never commit a keystore or send credentials in issues.

| Secret | Value |
| --- | --- |
| KEYSTORE_BASE64 | Base64 of the persistent keystore |
| KEYSTORE_PASS | Keystore password |
| KEYSTORE_ALIAS | Existing key alias, defaults to gphotosmod |
| KEY_PASS | Private key password, defaults to the store password |

The signing job uses a separate runner and requires a persistent key. Android updates need the same signing identity. If an older build used a disposable key, preserve local data before considering a reinstall. Verify the APK with `sha256sum -c SHA256SUMS` and compare `apksigner verify --print-certs` with a trusted previous build.

Before signing, the workflow compares the manifest, platform permissions and native libraries with the pinned Google APK. Android 15 and 16 emulators with [GmsCore v0.3.13.2.250932](https://github.com/ReVanced/GmsCore/releases/tag/v0.3.13.2.250932) pinned by SHA-256 test installation and launch without credentials or personal files. Before publication, a separate Android 17 (API 37) emulator checks the signed APK checksum and signing certificate, installs the exact release file and launches Photos. No emulator tests authentication, uploads, quota or the safety of the data sent by the app. The test runners discard temporary keys. See [SECURITY.md](SECURITY.md) for DNS monitoring, signing environment migration and recovery.

The build removes all-files access and package installation requests. Bulk file operations may be limited. Update via GitHub Releases. Use a compatible GmsCore installation for sign-in. Test alongside stock Photos with a noncritical account and a small backed-up photo set. Check launch, sign-in, local access, uploads, restore and update installation. The workflow explicitly selects Unlimited backup, GmsCore support and Custom branding. The storage toolkit and theme are excluded from the scheduled build. The backup patch changes the reported device identity. Google controls quota and eligibility. An APK build cannot establish whether an upload counts toward storage. Account behavior and storage policies can change. Keep independent backups before using any offload or duplicate removal functions. The workflow checks file identity and integrity. It cannot establish that third-party code is safe for personal photos.

## Maintenance

The hash lock targets Linux x86-64 with Python 3.12. Run `python -m pip install --require-hashes -r requirements.txt` in a matching virtual environment, then `python -m unittest discover -s .github/scripts` from the project root. Tests use synthetic APK resources. Android SDK build tools, Java 21 and Chromium are used in CI.

The previous schedule stopped when curl treated an absent release as fatal. The release check now accepts 404 as new and 200 as existing. Other responses fail closed. Only the release job in the weekly workflow can write repository contents. The provenance job signs GitHub attestations. Review any changes to main and protect workflow files since they control signing.
