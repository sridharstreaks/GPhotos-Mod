# Security and recovery

The weekly build modifies a proprietary app. The patch and GmsCore are additional code with access to data you allow. A passing launch test cannot demonstrate account safety, storage eligibility or reliable recovery of photos. Keep an independent copy of important originals.

## Before installing

1. Download the APK, SHA256SUMS and SIGNER.txt from the same [release](https://github.com/sridharstreaks/GPhotos-Mod/releases). Keep Play Protect enabled.
2. Run `sha256sum -c SHA256SUMS` and `apksigner verify --print-certs streaks-gphotos-*.apk` in a folder containing just one release. Compare the certificate SHA-256 with the independently recorded value below.
3. For newly attested APKs run `gh attestation verify streaks-gphotos-*.apk --repo sridharstreaks/GPhotos-Mod --signer-workflow sridharstreaks/GPhotos-Mod/.github/workflows/build_and_patch.yml`. Attestations link a specific digest to a workflow. Older releases predate this check. A weekly rebuild of the same upstream version can have a different digest.

| Pinned identity | SHA-256 |
| --- | --- |
| Release signing certificate | `e59c7e9172ac0d4eeac9275f325c244d5384d68918d165a049f43467ceafb267` |
| First signed APK, v8.3.0.1032258758 | `4ac49b188fa90dd60fde287565dee4d1e16d6dcd837adf997ec5dd8afb3e434a` |
| [Revision 2 APK](https://github.com/sridharstreaks/GPhotos-Mod/releases/tag/v8.3.0.1032258758-r2) | `75b99b1b743acd38c14a37935abb1e79ff9edf0a290d3be1aecc5f26fb870f9e` |
| [8.4 release](https://github.com/sridharstreaks/GPhotos-Mod/releases/tag/v8.4.0.1038368332-r2) | `93c0c595467f137069cf6583ed200b040abc0953bfa36f20e07d4c322c475c1d` |

A different certificate stops release signing. Investigate unexpected changes before editing the pin. Do not send private keys, OAuth tokens, full device logs or photo libraries in an issue.

## Reporting security concerns

Avoid sharing sensitive findings in a public issue. If [private reporting](https://github.com/sridharstreaks/GPhotos-Mod/security/advisories/new) is available, use it to report the affected release and impact. Otherwise, request a private contact channel without sharing exploit details, credentials or media.

## Revision 2 verification

The [release run](https://github.com/sridharstreaks/GPhotos-Mod/actions/runs/49141013945) rebuilt [the pinned patch source](https://github.com/kasimeka/morphe-patches/tree/538fcc319f1be30bad2dc1bd3c8d0b0276f78651) and used the rebuilt contents. Of 219 entries, 217 were identical. The manifest timestamp and the optional toolkit extension differed. Android disassembly showed an upload window of 200 files in the published extension and 20 in the source build. Weekly builds exclude the toolkit. The comparison accepts only the recorded pair of extension hashes and a timestamp-only manifest change. Other differences stop the build.

The APK passed installation and launch checks on Android 15, 16 and 17. The public file matches the signed APK tested on Android 17. The emulator reports contained no readable DNS questions. A lack of names does not imply a lack of network traffic.

## Sign-in and account safety

The automated tests use the standard [ReVanced GmsCore release](https://github.com/ReVanced/GmsCore/releases/tag/v0.3.13.2.250932), package `app.revanced.android.gms`. The tested APK SHA-256 is `62119f040d629a9cd3225f280649a464936730c6466cafb5b9dd5ded14269a65`. The [Morphe MicroG-RE project](https://github.com/MorpheApp/MicroG-RE#readme) lists the same package ID and publishes its own signing fingerprint. The APK hash above applies only to the tested ReVanced file. We have not run these emulator checks with MicroG-RE. Choose one provider and keep Play Protect enabled. The emulator verifies a GmsCore reference and account authenticator registration. It never enters credentials or uploads media. Test sign-in, a disposable upload and restore with a noncritical account. Check quota independently. Google may change eligibility or restrict modified clients.

## Administrator setup

Follow the [owner setup guide](docs/owner-setup.md) for the exact GitHub controls, key migration and verification steps. The environment name in a workflow does not protect a repository-scoped key. Restrict deployment to main and verify the environment copy before removing the repository copy.

An optional [administrator script](.github/security/protect.sh) can configure the ruleset and an empty deployment policy from a trusted local GitHub CLI session. It does not migrate secrets.

## Checks and limits

- [CodeQL](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/codeql.yml) scans Actions, Python and Java in the repository. No-build Java analysis does not cover Kotlin or the third-party binary. Check run summaries and the Security tab. Findings are reported separately from the APK release.
- [Source comparison](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/source-check.yml) uses an isolated runner with read-only repository and package access. It builds the pinned upstream commit without release credentials and compares archive contents on a second runner. Review different files before changing pins. Keep the CLI, upstream patch, Android package and certificate pins under review together.
- Android 15 and 16 launch a disposable test copy. Android 17 launches the signed artifact. No account is used. DNS summaries cover the emulator during startup, including Android and GmsCore. Raw captures remain on the temporary runner. Unrecognized names prompt review. Cached responses, encrypted DNS, IP-only traffic and activity after sign-in may be invisible.
- [Provider comparisons](.github/workflows/review.yml) check pinned KazeXor and De-Vanced builds separately. The historical Kasimeka comparison has its own known-difference policy, which never applies to automated promotions. Only archive timestamps and packaging metadata may vary in the new comparison. A new digest requires a matching successful preview, a source rebuild and repeated production checks. Baseline pins remain trusted independently of the periodic rebuild. Normal candidates check the published patch bundle SHA-256. Kazexor and De-Vanced also require the upstream release workflow attestation. These checks establish provenance and integrity, not code safety. Existing tags are preserved. A successful test run with no signing key publishes nothing.

## Release recovery

New versions are uploaded without changing Latest. The publisher compares all three remote asset digests to the local verified files before promotion. If post-promotion checks fail and the affected release is still Latest, it attempts to restore the previous verified pointer. A GitHub outage or loss of permissions may require manual recovery.

For a reported issue after release, use [Restore verified release](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/recover.yml) on main and enter `v8.3.0.1032258758`. The workflow verifies all three stored asset digests before restoring Latest. It does not remove other releases, rewrite commits, or downgrade a phone. After validating a new recovery point, review and update the pinned ID, asset digests, workflow confirmation and documentation together. Preserve local data before any uninstall.
