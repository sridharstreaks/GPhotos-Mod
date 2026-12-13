# Contributing to streaks-gphotos

For installation help, start with the [README](README.md). Check [existing issues](https://github.com/sridharstreaks/GPhotos-Mod/issues) before filing a report. Include the release tag, Android version, GmsCore version and whether this was a clean install or an upgrade. Keep private data out of issues and screenshots.

For changes, open a focused pull request from a separate branch. Describe the user-visible effect, tests performed and any new permissions or dependencies. Use synthetic media and accounts you control. Avoid committing APKs, signing material, raw network captures and device logs.

Run these checks from the project root with Python 3.12 on Linux x86-64 in a virtual environment.

```bash
python -m pip install --only-binary=:all: --require-hashes -r requirements.txt
python -m playwright install chromium
python -m unittest discover -s .github/scripts
python -m unittest discover -s .github/security
python -m unittest discover -s .github/updates
```

Changes to upstream versions should include the release link, source changes, artifact digest, compatibility evidence and the reason for each requested permission. Keep provider previews separate from release signing. See [release operations](docs/maintainers.md) for the review process.
