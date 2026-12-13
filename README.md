<img src=".github/icons/icon.png" width="88" alt="Blue and teal streaks-gphotos icon">

# streaks-gphotos

An unofficial Android build of Google Photos that installs alongside the original app. A distinct launcher icon and name make it easy to tell the two apart.

[Latest release](https://github.com/sridharstreaks/GPhotos-Mod/releases/latest) · [Verify your download](SECURITY.md#before-installing) · [Build results](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml)

## Features

| Feature | Standard release | Optional 8.3 extras |
| --- | --- | --- |
| Separate app identity and custom icon | Yes | Yes |
| GmsCore sign-in support | Yes | Yes |
| Backup device profile | Yes | Yes |
| AMOLED dark theme and timeline folder filters | No | Yes |
| Storage toolkit with duplicate detection and offloading | No | Yes |

The backup patch changes the device profile reported to Photos. The profile depends on the selected provider. **Google controls storage eligibility.** The patch cannot guarantee unlimited storage. Verify uploads and restores with a small test set and keep an independent copy of important photos.

Both builds share one package and signing identity. The manual extras build uses the older Kasimeka base. Android may block installation over a newer release. Its storage toolkit can move files and send originals to the trash.

## Security and compatibility

| Check | What the project verifies |
| --- | --- |
| Source and dependencies | Verifies the Google signature, checks pinned bundle hashes and requires upstream build attestations for Kazexor and De-Vanced. See [verification limits](SECURITY.md). |
| App permissions | Checks for added Android permissions, exported components and native library changes. Removes requests for all-files access and package installation. |
| Android 15, 16 and 17 | Tests installation and launch on emulators. Before publishing a new automatic release, Android 17 also tests an in-place upgrade with the signed APK. |
| Release integrity | Checks the signing certificate and published file digests. Provides SHA-256 checksums and GitHub build attestations. |

This build uses a project signing certificate. Google and Morphe do not publish it. The tests use no personal photos or accounts, so they cannot verify sign-in, privacy, backup reliability or quota usage. For sign-in, install [ReVanced GmsCore](https://github.com/ReVanced/GmsCore/releases/tag/v0.3.13.2.250932) separately. The tested package is `app.revanced.android.gms` (standard Android variant).

## Updates and patch sources

The [weekly build](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml) starts Sundays at 06:47 IST. It checks the newest standalone Photos APK against pinned community patches with [Morphe Desktop](https://github.com/MorpheApp/morphe-desktop). Only compatible upgrades that pass the release checks can replace Latest.

| Priority | Community source | Role |
| --- | --- | --- |
| 1 | [KazeXor by k4z3x0r](https://github.com/k4z3x0r/kazexor-patches) | Preferred provider |
| 2 | [Kasimeka](https://github.com/kasimeka/morphe-patches) | Fallback and legacy extras |
| 3 | [De-Vanced by RookieEnough](https://github.com/RookieEnough/De-Vanced) | Lightweight alternative |

[Patch previews](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/preview.yml) evaluate new upstream releases separately. The signed build uses reviewed version pins. Install updates from [GitHub Releases](https://github.com/sridharstreaks/GPhotos-Mod/releases).

[Security and recovery](SECURITY.md) · [Contributor documentation](docs/maintainers.md)
