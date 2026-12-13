# Release operations

For installation and verification see [Security and recovery](../SECURITY.md). Existing maintainers should preserve the current signing identity. Never paste private material into repository files, reports or workflow inputs.

## Reviewing updates

[Upstream checks](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/updates.yml) compare the versions in the build workflows with the latest stable GitHub releases and the newest standalone APK visible in the filtered APKMirror catalog. A warning indicates a candidate. A failed lookup leaves that input unknown. The check runs separately from production and never changes a pin. A newer Photos version triggers a trial of that exact version with the current source and tool pins. A failed patch or tool lookup leaves the overall check red but can still allow a Photos trial. Downloads must pass the Google certificate and package checks. The trial forces compatibility for testing, runs the manifest and native library checks, and attempts a clean installation and launch with a disposable key on each emulator. The unsigned artifact expires after one day. A passing trial does not qualify a version for automatic release.

Review candidates weekly. If the signed release falls more than two versions behind, investigate blocked checks and alternative supported sources. Preserve the package ID, certificate and app data across upgrades. Test an in-place upgrade with disposable data before changing patch providers. The job checks the latest catalog entry only and does not count skipped releases.

1. Check the patch release's supported Photos package and version. Review the source diff, dependencies and permissions before running new code. A newer catalog entry alone is insufficient.
2. To repeat a preliminary check manually, select **trial** in [Weekly streaks-gphotos](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml). This forces patch compatibility for an unsigned build. If catalog discovery fails, use a direct HTTPS APKMirror URL. Check the actual version and Google certificate.
3. For a patch update, review the exact source commit, release URL and SHA-256 in source-check.yml. Run the comparison on a review branch. Investigate every difference, including changes in embedded extensions. Retire obsolete exceptions in compare.py. Never accept an unexplained mismatch.
4. Update the Photos version, download page, cache key, APK hash and relevant tests together. For Desktop, update the CLI URL and SHA-256 together in both build_and_patch.yml and updates.yml. Verify version and signing checks still apply. For patch-only releases on the same Photos version, increment the release tag suffix in build_and_patch.yml. Never overwrite a published tag.
5. Validate on a branch before merging. A qualifying push to main can sign and publish automatically. Confirm Android 15–17 results, release digests and provenance. Test an upgrade with disposable data before relying on it. Review the recovery point separately.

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
