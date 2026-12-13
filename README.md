<img src=".github/icons/icon.png" width="88" alt="Blue and teal streaks-gphotos icon">

# streaks-gphotos

[![Latest release](https://img.shields.io/github/v/release/sridharstreaks/GPhotos-Mod?label=Release)](https://github.com/sridharstreaks/GPhotos-Mod/releases/latest)
[![Weekly build](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml/badge.svg?branch=main)](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml)
[![CodeQL](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/codeql.yml)

An unofficial Android build of Google Photos that installs alongside the original app. A distinct launcher icon and name make it easy to tell the two apart.

[Latest release](https://github.com/sridharstreaks/GPhotos-Mod/releases/latest) · [Verify your download](SECURITY.md#before-installing) · [Build results](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml)

## Install or update

1. For sign-in, install the [standard ReVanced GmsCore APK](https://github.com/ReVanced/GmsCore/releases/download/v0.3.13.2.250932/app.revanced.android.gms-250932004-signed.apk) if you do not already have the compatible package `app.revanced.android.gms`.
2. Open [Latest release](https://github.com/sridharstreaks/GPhotos-Mod/releases/latest) and expand **Assets**. Download the `streaks-gphotos-…apk` file and [verify the download](SECURITY.md#before-installing). Keep Play Protect enabled.
3. Install the APK and look for the blue and teal **streaks-gphotos** icon. The app uses `app.morphe.android.apps.photos`. Stock Google Photos can stay installed. Another modified app with the same package ID may conflict.
4. For an update, install over your existing project release. If Android rejects it, check the package, signing certificate and version before removing anything. Uninstalling can erase app data.

**Before trusting a backup**, try a disposable photo with a noncritical account. Check the uploaded file from a second device, download it again and verify storage usage. Keep a separate copy of important originals.

## Features

| Feature | Standard release | Optional 8.3 extras |
| --- | --- | --- |
| Separate app identity and custom icon | Yes | Yes |
| GmsCore sign-in support | Yes | Yes |
| Backup device profile | Yes | Yes |
| AMOLED dark theme and timeline folder filters | No | Yes |
| Storage toolkit with duplicate detection and offloading | No | Yes |

The backup patch changes the device profile reported to Photos. The profile depends on the selected provider. **Google controls storage eligibility.** The patch cannot guarantee unlimited storage. Account policies and eligibility may change.

Both builds share one package and signing identity. The manual extras build uses the older Kasimeka base. Android may block installation over a newer release. Its storage toolkit can move files and send originals to the trash.

## Security and compatibility

| Check | What the project verifies |
| --- | --- |
| Source and dependencies | Verifies the Google signature, checks pinned bundle hashes and requires upstream build attestations for Kazexor and De-Vanced. See [verification limits](SECURITY.md). |
| App permissions | Checks for added Android permissions, exported components and native library changes. Removes requests for all-files access and package installation. |
| Android 15, 16 and 17 | Tests installation and launch on emulators. Before publishing a new automatic release, Android 17 also tests an in-place upgrade with the signed APK. |
| Release integrity | Checks the signing certificate and published file digests. Provides SHA-256 checksums and GitHub build attestations. |

This build uses a project signing certificate. Google and Morphe do not publish it. The tests use no personal photos or accounts, so they cannot verify sign-in, privacy, backup reliability or quota usage.

### Verified release example

[Photos 8.4.0.1038368332-r2](https://github.com/sridharstreaks/GPhotos-Mod/releases/tag/v8.4.0.1038368332-r2) used KazeXor 1.136.0. The [build record](https://github.com/sridharstreaks/GPhotos-Mod/actions/runs/49154270417) shows the results for this release.

| Test | Result |
| --- | --- |
| Clean install, launch and GmsCore account service registration | Passed on Android 15, 16 and 17 emulators |
| Signed upgrade from 8.3 to 8.4 | Passed on Android 17 with an empty profile |
| Comparison with the Google-signed APK | No added platform permissions or exported components. All 40 native libraries matched. |
| Real sign-in, uploads, storage quota and restore | Untested |

## Updates and patch sources

The [weekly build](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml) starts Sundays at 06:47 IST. It checks the newest standalone Photos APK against pinned community patches with [Morphe Desktop](https://github.com/MorpheApp/morphe-desktop). A provider must apply every required patch and pass the device checks. An incompatible build leaves the previous release available. A weekly check does not guarantee a new release or install anything on your phone.

| Priority | Community source | Role |
| --- | --- | --- |
| 1 | [KazeXor by k4z3x0r](https://github.com/k4z3x0r/kazexor-patches) | Preferred provider |
| 2 | [Kasimeka](https://github.com/kasimeka/morphe-patches) | Fallback and legacy extras |
| 3 | [De-Vanced by RookieEnough](https://github.com/RookieEnough/De-Vanced) | Lightweight alternative |

[Patch previews](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/preview.yml) evaluate new upstream releases separately. The signed build uses reviewed version pins. Install updates from [GitHub Releases](https://github.com/sridharstreaks/GPhotos-Mod/releases).

## Community

[Report a bug](https://github.com/sridharstreaks/GPhotos-Mod/issues/new?template=bug.yml) · [Contribute](CONTRIBUTING.md) · [Security and recovery](SECURITY.md)

The [MIT license](LICENSE) covers this project’s original code. Google Photos, GmsCore, Morphe and the community patches remain subject to their respective terms and licenses. This is an independent project.
