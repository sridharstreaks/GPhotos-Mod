# Release operations

For installation and verification see [Security and recovery](../SECURITY.md). Existing maintainers should preserve the current signing identity. Never paste private material into repository files, reports or workflow inputs.

## Reviewing updates

The [production workflow](../.github/workflows/build_and_patch.yml) calls [provider discovery](../.github/workflows/updates.yml) on Sundays and on qualifying main changes. The fixed 8.3 input is the legacy baseline. Newer standalone Photos releases are tested without forcing compatibility. The catalog counts distinct visible major/minor versions newer than Latest and warns above two. The count excludes unseen releases.

1. Review each provider's patch log, Android checks and GmsCore registration. A skipped or partially applied patch cannot qualify. The first provider to pass in priority order is selected. A failed job or a missing attestation can hold publication. A failed release leaves the previous download available.
2. [Preview](../.github/workflows/preview.yml) checks for new patch bundles every Sunday at 02:07 IST. It uses a separate run without release secrets. Compare source changes, verify provenance and inspect runtime behavior before updating [provider pins](../.github/updates/providers.json). A successful preview never changes a pin. Review GmsCore and Desktop separately. Update Desktop in both workflows and GmsCore in the emulator script and dependency monitor.
3. The normal automatic path rechecks stock and candidate files on a fresh runner. It checks version names and Android version codes against the currently published signed app, then tests the actual signed upgrade on Android 17. Existing versions are left alone. Do not uninstall to work around an upgrade failure.
4. To test without publishing, run **Check upstream versions**. Run **Weekly streaks-gphotos** with **automatic** off to exercise the legacy source rebuild. The legacy **trial** forces compatibility for diagnostics only. The **extras** option produces a separate 8.3 artifact. To update this legacy build, review the exact source, compare archive differences and change the APK hash, cache key and version together.
5. For a signing migration, use the legacy build with **automatic** disabled to generate a signed artifact even if the latest version has already shipped. Compare the certificate before removing the repository secret. Never use a new key for an existing installation.

## Signing options for independent builds

A fork needs its own certificate pin in verify.py and its own publication and recovery settings. Follow the [administrator setup](../SECURITY.md#administrator-setup) before adding credentials. Generating a different key breaks update continuity.

### One-time setup for a new anonymous signing identity

Only use this for a new installation or if the previous key is unavailable. If you have an existing release keystore, use the keystore method below instead. Protect the main branch and review who can edit workflows before adding a signing key.

1. Download [signing-setup.html](../signing-setup.html) as a file and open it locally in a browser with Web Crypto support. It works offline and contains no external scripts.
2. Generate once. Save the private key in a password manager before closing the page. Never share it or put it in an issue, chat, commit or workflow input.
3. Add a signing environment secret named `STREAKS_SIGNING_KEY` with the copied value. Do not configure both signing methods.
4. Clear the clipboard and run [Weekly streaks-gphotos](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml) on main. Leave trial off. Save the signer certificate fingerprint from SIGNER.txt with your backup.

The secret is a base64 PKCS#8 RSA private key. The signing job uses it to produce a stable X.509 certificate named streaks-gphotos without personal details. The repository and publication history remain public. Keep the same private key and certificate construction for future updates. GitHub does not let you retrieve the secret later.

### Keep the key on your own computer

When no signing secrets are set, Actions uploads the unsigned build for seven days, tests signing with a disposable key on an isolated runner and discards the test signature. No release is published. For local signing, download the unsigned artifact from the successful main run, extract `aligned.apk` and compare its SHA-256 with the run summary. Use a trusted checkout of this repository, Bash, Python 3, a JDK and Android SDK Build Tools 37.0.0.

```bash
export TOOLS="$ANDROID_HOME/build-tools/37.0.0"
bash .github/scripts/sign-local.sh /path/to/aligned.apk /private/path/photos.p12 gphotosmod
```

Use your original keystore and alias for updates. For a first install only, you can create a new key with `keytool -genkeypair -storetype PKCS12 -keystore "$HOME/photos.p12" -alias gphotosmod -keyalg RSA -keysize 3072 -validity 10000`. Keep the key outside your checkout. Back it up securely. The helper prompts for the password and prints the verified signing certificate. Avoid sharing the key or password.

### Automatic signing with a pre-existing keystore

Protect the main branch and restrict repository write access before adding signing secrets. Anyone who can modify a workflow that receives those secrets could access the signing key. Consider a deployment environment with branch restrictions and required approval if you want manual review before signing.

Use the protected signing environment for the existing release key. Keep a secure offline copy. Never commit a keystore or send credentials in issues.

| Secret | Value |
| --- | --- |
| KEYSTORE_BASE64 | Base64 of the persistent keystore |
| KEYSTORE_PASS | Keystore password |
| KEYSTORE_ALIAS | Existing key alias, defaults to gphotosmod |
| KEY_PASS | Private key password, defaults to the store password |

The signing job uses a separate runner and requires a persistent key. Android updates need the same signing identity. If an older build used a disposable key, preserve local data before considering a reinstall. Verify the APK with `sha256sum -c SHA256SUMS` and compare `apksigner verify --print-certs` with a trusted previous build.

## Maintenance

The hash lock targets Linux x86-64 with Python 3.12. Run `python -m pip install --require-hashes -r requirements.txt` in a matching virtual environment, then `python -m unittest discover -s .github/scripts` from the project root. Tests use synthetic APK resources. Android SDK build tools, Java 21 and Chromium are used in CI.

The release check accepts 404 as new and 200 as existing. Other responses fail closed. Only the release job in the weekly workflow can write repository contents. The provenance job signs GitHub attestations. Review any changes to main and protect workflow files since they control signing.
