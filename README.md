# streaks-gphotos

Unofficial personal Android build. The launcher name is **streaks-gphotos**. The package `app.morphe.android.apps.photos` can coexist with Google's `com.google.android.apps.photos`. The build keeps the blue and teal artwork at [.github/icons/icon.png](.github/icons/icon.png) for standard, round and adaptive launcher resources. Android themed icons use the patch bundle's monochrome design.

## Weekly builds

[Actions](../../actions/workflows/build_and_patch.yml) runs Sundays at 06:47 IST (01:17 UTC), on build changes to main, or manually. A normal run rebuilds the pinned version and keeps a signed artifact for 14 days. Only a missing release tag triggers publication. Existing releases remain unchanged. The former original-package variant and custom updater overlay are inactive. Check [Releases](../../releases) for updates.

| Input | Selected version |
| --- | --- |
| [Photos universal nodpi APK](https://www.apkmirror.com/apk/google-inc/photos/google-photos-8-3-0-1032258758-release/google-photos-8-3-0-1032258758-3-android-apk-download/) | 8.3.0.1032258758 |
| [kasimeka patches](https://github.com/kasimeka/morphe-patches/releases/tag/v1.2.1) | 1.2.1 |
| [Morphe Desktop](https://github.com/MorpheApp/morphe-desktop/releases/tag/v2.7.0) | 2.7.0 |

The supported version is fixed until pins are reviewed. For a newer Photos version choose **Run workflow** and enable **trial**. This forces compatibility for an unsigned test artifact only. If the catalog fails, supply a direct HTTPS APKMirror download URL. In normal mode the base file must still match the pinned hash. Update the version, download page and SHA-256 together after reviewing compatibility. Check the patch bundle and CLI release hashes against the workflow when updating them.

## Signing and installation

Use the existing release key in Settings → Secrets and variables → Actions. Keep a secure offline copy. Never commit a keystore or send credentials in issues.

| Secret | Value |
| --- | --- |
| KEYSTORE_BASE64 | Base64 of the persistent keystore |
| KEYSTORE_PASS | Keystore password |
| KEYSTORE_ALIAS | Existing key alias, defaults to gphotosmod |
| KEY_PASS | Private key password, defaults to the store password |

The signing job uses a separate runner and requires a persistent key. Android updates need the same signing identity. If an older build used a disposable key, preserve local data before considering a reinstall. Verify the APK with `sha256sum -c SHA256SUMS` and compare `apksigner verify --print-certs` with a trusted previous build.

The build removes all-files access and package installation requests. Bulk file operations may be limited. Update via GitHub Releases. Use a compatible GmsCore installation for sign-in. Test alongside stock Photos with a noncritical account and a small backed-up photo set. Check launch, sign-in, local access, uploads, restore and update installation. The bundle includes a modified backup profile, storage tools and AMOLED theme. Account behavior and storage policies can change. Keep independent backups before using any offload or duplicate removal functions. The workflow checks file identity and integrity. It cannot establish that third-party code is safe for personal photos.

## Maintenance

Run `python -m pip install -r requirements.txt` in a virtual environment, then `python -m unittest discover -s .github/scripts` from the project root. Tests use synthetic APK resources. Android SDK build tools, Java 21 and Chromium are used in CI.

The previous schedule stopped when curl treated an absent release as fatal. The release check now accepts 404 as new and 200 as existing. Other responses fail closed. Only the release job has write access. Review any changes to main and protect workflow files since they control signing.
