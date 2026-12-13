<img src=".github/icons/icon.png" width="88" alt="Blue and teal streaks-gphotos icon">

# streaks-gphotos

An unofficial Android build of Google Photos that installs alongside the original app. A distinct launcher icon and name make it easy to tell the two apart.

[Latest release](https://github.com/sridharstreaks/GPhotos-Mod/releases/latest) · [Verify your download](SECURITY.md#before-installing) · [Build results](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml)

## Features

| Feature | Standard release | Optional extras build |
| --- | --- | --- |
| Separate app identity and custom icon | Yes | Yes |
| GmsCore sign-in support | Yes | Yes |
| Unlimited backup patch | Yes | Yes |
| AMOLED dark theme and timeline folder filters | No | Yes |
| Storage toolkit with duplicate detection and offloading | No | Yes |

The backup patch reports a first-generation Pixel XL for Original quality and a Pixel 5 for Storage saver by default. **Google controls storage eligibility.** The patch cannot guarantee unlimited storage. Verify uploads and restores with a small test set and keep an independent copy of important photos.

Both builds use the same package and signing identity, so installing one replaces the other. The extras build is available as a manual workflow artifact. Its storage toolkit can move files and send originals to the trash.

## Security and compatibility

| Check | What the project verifies |
| --- | --- |
| Source and dependencies | Checks the Google APK signature, pins build inputs and compares rebuilt community patches with their published bundle. [Known differences](SECURITY.md#revision-2-verification) are documented. |
| App permissions | Checks for added Android permissions, exported components and native library changes. Removes requests for all-files access and package installation. |
| Android 15, 16 and 17 | Tests installation and launch on emulators. Android 17 uses the signed release APK. |
| Release integrity | Checks the signing certificate and published file digests. Provides SHA-256 checksums and GitHub build attestations. |

This build uses a project signing certificate. Google and Morphe do not publish it. The tests use no personal photos or accounts, so they cannot verify sign-in, privacy, backup reliability or quota usage. A compatible GmsCore installation is required for sign-in.

## Updates and patch sources

[Weekly checks](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/updates.yml) detect new Photos, patch and desktop tool versions. When a newer standalone Photos APK is available, the project tries the current patches on it and tests successful builds on Android 15–17. These trials use disposable keys and never publish releases. Patch and tool changes require review. The [Sunday build](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml) runs at 06:47 IST with reviewed versions. Existing releases stay available. Install updates from [GitHub Releases](https://github.com/sridharstreaks/GPhotos-Mod/releases).

The project uses the official [Morphe Desktop](https://github.com/MorpheApp/morphe-desktop) tool. The [official patch collection](https://github.com/MorpheApp/morphe-patches) does not currently include the Google Photos features above. [Kasimeka’s community patches](https://github.com/kasimeka/morphe-patches) provide them.

[Security and recovery](SECURITY.md) · [Contributor documentation](docs/maintainers.md)
