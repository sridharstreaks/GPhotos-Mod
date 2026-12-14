<img src=".github/icons/icon.png" width="88" alt="Blue and teal streaks-gphotos icon">

# streaks-gphotos

[![Latest release](https://img.shields.io/github/v/release/sridharstreaks/GPhotos-Mod?label=Release)](https://github.com/sridharstreaks/GPhotos-Mod/releases/latest)
[![Weekly build](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml/badge.svg?branch=main)](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml)
[![CodeQL](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/codeql.yml)

An unofficial Android build of Google Photos that installs alongside the original app. A distinct launcher icon and name make it easy to tell the two apart.

## Download and install

**[Download streaks-gphotos](https://github.com/sridharstreaks/GPhotos-Mod/releases/latest)** · **[Download MicroG-RE from Morphe](https://github.com/MorpheApp/MicroG-RE/releases/latest)**

1. **Set up sign-in.** If sign-in already works, keep your current GmsCore. For a fresh install, open Morphe’s **Assets** and choose the universal `microg-<version>.apk` if unsure. The [standard ReVanced GmsCore APK](https://github.com/ReVanced/GmsCore/releases/download/v0.3.13.2.250932/app.revanced.android.gms-250932004-signed.apk) is the alternative used in our emulator tests. Install **only one**. Both use `app.revanced.android.gms`. Android may reject a switch between builds signed by different publishers.
2. **Install streaks-gphotos.** Open the [latest release](https://github.com/sridharstreaks/GPhotos-Mod/releases/latest), expand **Assets** and choose `streaks-gphotos-v…apk`. Skip the source archives. [Verify the APK](SECURITY.md#before-installing), keep Play Protect enabled and install it. Open the blue and teal **streaks-gphotos** icon.
3. **Check backup.** Sign in with a noncritical account and try one disposable photo. Check it from another device, download it again and verify storage usage. Keep a separate copy of important originals.

**Updating?** Install the latest project APK over your existing copy. If Android rejects it, check the package, certificate and version before uninstalling anything. Removing an app can erase its data.

[Features](#features) · [Morphe Control Hub](#where-is-the-morphe-control-hub) · [Build comparison](#build-comparison) · [Weekly workflow](#weekly-workflow) · [Credits](#credits)

## Features

- **Side-by-side installation.** Keep Google Photos installed. This app uses its own icon, name and package ID (`app.morphe.android.apps.photos`). Other modified builds with the same ID may conflict.
- **Google account sign-in.** A separate GmsCore app provides account services. Morphe Manager is unnecessary for the prebuilt APK.
- **Backup device profile.** The selected patch changes the device profile Photos sees. **Google controls storage eligibility. Unlimited backup is not guaranteed.** Google may change its policies or restrict modified clients.

### Where is the Morphe Control Hub?

[Akash Sriram’s archived patch suite](https://github.com/Akash-Sriram/morphe-google-photos) added the Hub to Photos Settings through a separate **Morphe settings** patch. Our [8.4-r2 release](https://github.com/sridharstreaks/GPhotos-Mod/releases/tag/v8.4.0.1038368332-r2) uses KazeXor for sign-in, side-by-side installation and the backup profile. It has no equivalent Hub. Use Photos settings for backup preferences. Installing MicroG-RE or enabling extras does not restore Akash’s menu.

## Build comparison

| Feature | Standard release | Optional extras |
| --- | --- | --- |
| Separate app identity and custom icon | Yes | Yes |
| GmsCore sign-in support | Yes | Yes |
| Backup device profile | Yes | Yes |
| AMOLED dark theme and timeline folder filters | No | Yes |
| Storage cleanup tools (provider dependent) | No | Yes |

The public download is the **standard release**. Extras are a separate build for testing.

Both builds use the same Photos selection, package and signing identity. Installing one replaces the other. In [Weekly streaks-gphotos](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml), maintainers can run **extras** with **trial** off and download the **signed-extras** artifact. It never replaces the public release.

KazeXor offers duplicate and large-video cleanup. Kasimeka offers a different storage toolkit with offloading when supported. De-Vanced has no extras profile. Cleanup can remove files. Keep an independent backup and test only with disposable copies.

## Advanced guide

### Security and compatibility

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

### Weekly workflow

At 02:07 IST on Sundays, [patch previews](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/preview.yml) evaluate new upstream releases without release signing. The [weekly build](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml) starts Sundays at 06:47 IST. It checks the newest standalone Photos APK against pinned community patches with [Morphe Desktop](https://github.com/MorpheApp/morphe-desktop). A provider must apply every required patch and pass the device checks. An incompatible build leaves the previous release available. A weekly check does not guarantee a new release or install anything on your phone.

| Priority | Community source | Role |
| --- | --- | --- |
| 1 | [KazeXor by k4z3x0r](https://github.com/k4z3x0r/kazexor-patches) | Preferred provider |
| 2 | [Kasimeka](https://github.com/kasimeka/morphe-patches) | Fallback with optional storage toolkit |
| 3 | [De-Vanced by RookieEnough](https://github.com/RookieEnough/De-Vanced) | Lightweight alternative |

Eligible KazeXor and De-Vanced updates can advance automatically after source, provenance and Android checks. The project keeps pinned versions for fallback. [Release policy](docs/maintainers.md#reviewing-updates) explains the gates. Install updates from [GitHub Releases](https://github.com/sridharstreaks/GPhotos-Mod/releases).

[Source verification](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/review.yml) rebuilds pinned KazeXor and De-Vanced bundles monthly and after relevant changes. Automatic patch upgrades require a successful preview for the same repository commit, provider, patch version, bundle digest and Photos version. Major version changes and changes to build tooling need manual review. Matching a published bundle to source cannot prove that the code is safe.

## Credits

Thanks to the people who made this project possible.

- [Akash Sriram](https://github.com/Akash-Sriram) for [GooglePhotos-Patched](https://github.com/Akash-Sriram/GooglePhotos-Patched) and [Morphe Google Photos](https://github.com/Akash-Sriram/morphe-google-photos), the starting point and reference for this project.
- [k4z3x0r](https://github.com/k4z3x0r/kazexor-patches), [kasimeka](https://github.com/kasimeka/morphe-patches) and [RookieEnough](https://github.com/RookieEnough/De-Vanced) for their community patch collections.
- [Morphe](https://github.com/MorpheApp) for [Morphe Desktop](https://github.com/MorpheApp/morphe-desktop) and [MicroG-RE](https://github.com/MorpheApp/MicroG-RE), and the [microG](https://github.com/microg/GmsCore) and [ReVanced](https://github.com/ReVanced/GmsCore) teams for account services.
- [APKMirror](https://www.apkmirror.com/apk/google-inc/photos/) for hosting the Google-signed Photos packages used as build inputs.

Maintained by [sridharstreaks](https://github.com/sridharstreaks). OpenAI Codex assisted with workflow development, testing and documentation. Credits do not imply endorsement.

## Community

[Report a bug](https://github.com/sridharstreaks/GPhotos-Mod/issues/new?template=bug.yml) · [Contribute](CONTRIBUTING.md) · [Security and recovery](SECURITY.md)

The [MIT license](LICENSE) covers this project’s original code. Google Photos, GmsCore, Morphe and the community patches remain subject to their respective terms and licenses. This is an independent project.
