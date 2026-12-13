# Protect the weekly signing key

These steps are for the repository owner. Anyone installing the app can go straight to the [download and verification guide](../README.md#install-or-update).

Use a browser signed into the owner account. On a phone, switch to the desktop site if GitHub hides the sidebar. Keep the original private key backup available in your password manager. **Do not generate a replacement.** A different key would break updates for existing installations. Never send a key or a screenshot of its value to anyone.

## 1. Protect main

Open [Settings → Rules → Rulesets](https://github.com/sridharstreaks/GPhotos-Mod/settings/rules). Choose **New ruleset → New branch ruleset**. If an existing rule targets main, review it first. Overlapping rules can still require a second reviewer.

| Setting | For a solo maintainer |
| --- | --- |
| Ruleset name | Protect main |
| Enforcement status | Active |
| Bypass list | Empty |
| Target branches | Add target → Include default branch. Confirm the default branch is `main`. Alternatively include the pattern `main` only. |
| Restrict deletions | On |
| Block force pushes | On |
| Require a pull request before merging | On |
| Required approvals | **0** |
| Require conversation resolution before merging | On |
| Require review from Code Owners | Off |
| Require approval of the most recent reviewable push | Off |
| Restrict creations and Restrict updates | Both off |
| Require status checks to pass | Leave off for this initial setup |
| Require deployments to succeed before merging | Off. Signing happens after merge. |
| Other rules in this new ruleset | Leave at defaults |

Click **Create**. Reopen the rule and verify **Active** and the target branch. Use a new branch and pull request for future edits. You can merge your own pull request. Zero approvals prevents a solo-maintainer lockout, but anyone with merge rights can also merge without independent review. Limit write access to the owner. Once another trusted maintainer is available, consider one independent approval for changes to workflows and signing scripts.

## 2. Restrict the signing environment

Open [Settings → Environments](https://github.com/sridharstreaks/GPhotos-Mod/settings/environments) and select **apk-signing**. If absent, choose **New environment**, enter exactly `apk-signing` and select **Configure environment**.

1. Under **Deployment branches and tags**, choose **Selected branches and tags**.
2. Click **Add deployment branch or tag rule**. Choose **Branch**, enter `main`, then click **Add rule**. The finished list should have just one branch named `main`. Remove unintended wildcard and tag entries after confirming they are unnecessary.
3. Leave **Required reviewers** and **Wait timer** off for unattended releases. If **Allow administrators to bypass configured protection rules** is shown, turn it off. Save any pending changes.
4. Reopen the environment. Verify that only the exact branch `main` is listed before adding the key. Neither **No restriction** nor **Protected branches only** limits access to that one named branch.

This restriction applies to jobs using the environment. Other workflows on main can also request that environment. Review changes to every workflow before merging.

## 3. Copy the existing identity and verify it

1. In **apk-signing → Environment secrets**, select **Add environment secret** or **Add secret**.
2. Enter `STREAKS_SIGNING_KEY` as the name. Paste the **original saved value** into the secret field. Choose **Add secret** and clear the clipboard. Do not put it in Variables. GitHub cannot display the old value for copying. If you cannot locate your backup, stop here and keep the repository secret.
3. Confirm the name appears under **Environment secrets** for `apk-signing`. Keep the repository copy for the first test. GitHub gives a same-named environment secret priority in jobs using that environment.
4. Open [Actions → Weekly streaks-gphotos](https://github.com/sridharstreaks/GPhotos-Mod/actions/workflows/build_and_patch.yml). Click **Run workflow**, choose `main`, turn **automatic**, **extras** and **trial** off, and leave **direct_apk_url** empty. Click **Run workflow**. This exercises the pinned legacy build even when there is no new release. Its existing 8.3 tag should be left alone. Do not install the older test artifact.
5. Open the new run. Check that **sign** and **android17** both passed, and that the **signed** artifact exists. A green run with skipped signing is insufficient. Download the signed artifact and open `SIGNER.txt`. Compare the certificate SHA-256 digest with the value below. The APK checksum is a different value.

```text
e59c7e9172ac0d4eeac9275f325c244d5384d68918d165a049f43467ceafb267
```

6. **Only after a match**, open [Settings → Secrets and variables → Actions](https://github.com/sridharstreaks/GPhotos-Mod/settings/secrets/actions). Locate **Repository secrets**. Delete only the `STREAKS_SIGNING_KEY` row in that section. Preserve the environment entry and offline backup. If the repository entry is already absent, skip deletion.
7. Repeat the same test. This second successful signed build confirms the workflow works without the repository copy. For ordinary releases, leave **automatic** on. Scheduled runs need no changes.

### If something goes wrong

- **The first test fails or signing is skipped.** Leave the repository copy in place. Check the exact environment name, branch rule, key name and backed-up value. A failed legacy APK download does not verify the key.
- **The second test fails.** Restore the original backed-up value in the environment. Keep the current release in place while investigating. Never edit the pinned public fingerprint to silence an error.
- **A pull request still requires approval.** Check all active rulesets and classic branch protection. A second rule requiring one approval still applies.
- **The signing job waits for approval.** Check the environment's required reviewers and wait timer. Choose whether to keep manual approval or return to unattended signing.

## Final checks before public promotion

Enable [two-factor authentication](https://github.com/settings/security), save recovery codes, and review [collaborator access](https://github.com/sridharstreaks/GPhotos-Mod/settings/access). Check [Actions settings](https://github.com/sridharstreaks/GPhotos-Mod/settings/actions) for read-only default workflow permissions. Leave permission to create and approve pull requests disabled. Keep fork contributions subject to review and never share signing secrets with fork workflows.

Review permission to redistribute the modified application and bundled third-party components. The repository license covers the owner's original code. Keep an independent copy of photos and test authentication, uploads, quota and restore with disposable media before recommending the release to others.

[GitHub rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository) · [Deployment environments](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) · [Secret precedence](https://docs.github.com/en/actions/reference/security/secrets)

## Public repository settings

On the repository home page, click the gear beside **About**. A suggested description is “Unofficial Google Photos build for Android with a separate app identity, weekly compatibility checks, verified releases and Android 15–17 emulator tests.” Suggested topics include `android`, `google-photos`, `morphe`, `gmscore` and `github-actions`. Keep the Releases section visible.

In repository settings, enable **Private vulnerability reporting** if available. Keep security reports separate from the public bug form. Review the latest release from a signed-out browser before sharing it.
