# Release operations

For installation and verification see [Security and recovery](../SECURITY.md). Existing maintainers should preserve the current signing identity. Never paste private material into repository files, reports or workflow inputs.

## Reviewing updates

[Weekly streaks-gphotos](../.github/workflows/build_and_patch.yml) uses the same current Photos candidates for normal builds, signing tests and optional extras. The automatic release runs Sundays at 06:47 IST and on qualifying main changes. The project also retains historical releases for recovery.

| Manual selection | Result |
| --- | --- |
| Automatic on, extras and trial off | Publish an eligible new release after qualification |
| All three off | Sign the current candidate for verification without publishing |
| Extras on, trial off | Sign compatible extras as a separate artifact only |
| Trial on | Test without release signing or publication, including when extras is selected |

[Preview](../.github/workflows/preview.yml) runs Sundays at 02:07 IST without signing credentials. It evaluates stable upstream changes and selects the highest-priority compatible candidate. Automatic promotion currently covers KazeXor and De-Vanced. Kasimeka, GmsCore, Desktop, major version changes, unrelated histories, build tooling and unrecognized paths require review. A preview can reject an incompatible release while production keeps the working pins.

1. Verify the release digest, upstream release workflow attestation, requested patches, manifest and library comparisons, GmsCore registration and Android 15–17 launches.
2. Resolve the release tag to a commit, check ancestry and changed paths, then rebuild that commit on an isolated runner. Compare archive entries on a fresh runner. Any unexplained difference stops eligibility.
3. A successful main preview records a GitHub job name binding the provider, version, digest and Photos version. Production checks GitHub job metadata for the same repository and commit. It never downloads preview executables for signing. Missing evidence leaves the [pins](../.github/updates/providers.json) in use. Updating the repository invalidates old preview evidence. Run Preview again if needed.
4. Production fetches and verifies the selected bundle again, repeats compatibility and device checks and compares the result with the previous release. A higher patch version from the same provider can produce another revision on the same Photos version. The signed Android 17 upgrade test and GitHub provenance are required before publishing. A downgrade or unsupported update leaves the existing release available.
5. For a permanent baseline change, review the diff and update the provider commit, version and SHA-256 together. Pin changes still go through a pull request. Review GmsCore in the emulator script and dependency monitor, and Desktop in updates.yml. The catalog warns when it sees more than two newer minor versions. Discovery can miss releases.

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
