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

A different certificate stops release signing. Investigate unexpected changes before editing the pin. Do not send private keys, OAuth tokens, full device logs or photo libraries in an issue.

| [Revision 2 APK](https://github.com/sridharstreaks/GPhotos-Mod/releases/tag/v8.3.0.1032258758-r2) | `75b99b1b743acd38c14a37935abb1e79ff9edf0a290d3be1aecc5f26fb870f9e` |

## Revision 2 verification

The [release run](https://github.com/sridharstreaks/GPhotos-Mod/actions/runs/49141013945) rebuilt [the pinned patch source](https://github.com/kasimeka/morphe-patches/tree/538fcc319f1be30bad2dc1bd3c8d0b0276f78651) and used the rebuilt contents. Of 219 entries, 217 were identical. The manifest timestamp and the optional toolkit extension differed. Android disassembly showed an upload window of 200 files in the published extension and 20 in the source build. Weekly builds exclude the toolkit. The comparison accepts only the recorded pair of extension hashes and a timestamp-only manifest change. Other differences stop the build.

The APK passed installation and launch checks on Android 15, 16 and 17. The public file matches the signed APK tested on Android 17. The emulator reports contained no readable DNS questions. A lack of names does not imply a lack of network traffic.

## Sign-in and account safety

Use the standard [ReVanced GmsCore release](https://github.com/ReVanced/GmsCore/releases/tag/v0.3.13.2.250932), package `app.revanced.android.gms`. The tested APK SHA-256 is `62119f040d629a9cd3225f280649a464936730c6466cafb5b9dd5ded14269a65`. Install it separately and keep Play Protect enabled. The emulator verifies a GmsCore reference and account authenticator registration. It never enters credentials or uploads media. Test sign-in, a disposable upload and restore with a noncritical account. Check quota independently. Google may change eligibility or restrict modified clients.

## Administrator setup

The workflow targets the `apk-signing` environment. Naming an environment in YAML does not restrict a repository secret. Until the migration below, anyone able to change a workflow may be able to misuse the repository signing key.

1. Review [protect.sh](.github/security/protect.sh). On a trusted computer authenticated to GitHub CLI as the repository administrator, run `bash .github/security/protect.sh`. It targets this repository only. It creates a pull-request rule for main with zero required approvals, blocks force pushes and deletion, and configures an empty signing environment to accept the main branch only. It does not replace existing rules or configure accounts. Confirm the result in [Rulesets](https://github.com/sridharstreaks/GPhotos-Mod/settings/rules) and [Environments](https://github.com/sridharstreaks/GPhotos-Mod/settings/environments). The same settings can be applied directly in those screens.
2. In Environments → apk-signing, verify that only the main branch can deploy. Add the exact backed-up STREAKS_SIGNING_KEY as an environment secret. Do not generate a new key. A same-named environment secret takes precedence during the signing job.
3. Run the weekly workflow on main with **automatic** disabled to test the signing key even when there is no upgrade. Verify the signed artifact certificate matches the pin. Only then remove the same-named **repository** secret from [Actions secrets](https://github.com/sridharstreaks/GPhotos-Mod/settings/secrets/actions). Retain the offline backup and run once more.
4. Keep write access limited and enable two-factor authentication. Zero approvals suits a solo repository. For shared ownership, add independent review of workflow changes. An environment reviewer would introduce a weekly manual approval.

## Checks and limits

- [CodeQL](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/codeql.yml) scans Actions, Python and Java in the repository. No-build Java analysis does not cover Kotlin or the third-party binary. Check run summaries and the Security tab. Findings are reported separately from the APK release.
- [Source comparison](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/source-check.yml) uses an isolated runner with read-only repository and package access. It builds the pinned upstream commit without release credentials and compares archive contents on a second runner. Review different files before changing pins. Keep the CLI, upstream patch, Android package and certificate pins under review together.
- Android 15 and 16 launch a disposable test copy. Android 17 launches the signed artifact. No account is used. DNS summaries cover the emulator during startup, including Android and GmsCore. Raw captures remain on the temporary runner. Unrecognized names prompt review. Cached responses, encrypted DNS, IP-only traffic and activity after sign-in may be invisible.
- Automatic Photos upgrades use pinned providers and tools. The legacy 8.3 rebuild is the only path that performs the source comparison above. Normal candidates check the published patch bundle SHA-256. Kazexor and De-Vanced also require the upstream release workflow attestation. These checks establish provenance and integrity, not code safety. Existing tags are preserved. A successful test run with no signing key publishes nothing.

## Release recovery

New versions are uploaded without changing Latest. The publisher compares all three remote asset digests to the local verified files before promotion. If post-promotion checks fail and the affected release is still Latest, it attempts to restore the previous verified pointer. A GitHub outage or loss of permissions may require manual recovery.

For a reported issue after release, use [Restore verified release](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/recover.yml) on main and enter `v8.3.0.1032258758`. The workflow verifies all three stored asset digests before restoring Latest. It does not remove other releases, rewrite commits, or downgrade a phone. After validating a new recovery point, review and update the pinned ID, asset digests, workflow confirmation and documentation together. Preserve local data before any uninstall.
