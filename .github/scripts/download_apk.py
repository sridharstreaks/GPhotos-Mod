#!/usr/bin/env python3
"""
Download Google Photos APK from APKMirror.

Hardened notes:
- Only allow HTTPS APKMirror URLs for manual direct downloads.
- Validate output before treating it as a real APK.
- Fail fast on suspicious or truncated files.
- Keep the fallback Playwright logic but do not write untrusted content silently.
"""
import os
import re
import argparse
import urllib.parse
import time
import zipfile

DEFAULT_VARIANT_URL = (
    "https://www.apkmirror.com/apk/google-inc/photos/"
    "variant-%7B%22dpis_slug%22%3A%5B%22nodpi%22%5D%2C"
    "%22arches_slug%22%3A%5B%22arm64-v8a%22%2C%22armeabi-v7a%22%2C%22x86%22%2C%22x86_64%22%5D%7D/"
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;"
        "q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8"
    ),
}

MAX_DOWNLOAD_BYTES = 500 * 1024 * 1024
MIN_APK_SIZE_BYTES = 1_000_000

# ---------------------------------------------------------------------------
# Security helpers
# ---------------------------------------------------------------------------


def _validate_direct_url(url: str) -> str:
    """Allow only HTTPS APKMirror URLs for manual direct input."""
    if not url:
        raise ValueError("URL is empty")
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https":
        raise ValueError("Only HTTPS URLs are allowed.")
    if (parsed.hostname not in {"www.apkmirror.com", "apkmirror.com", "download.apkmirror.com"}
            or parsed.username is not None or parsed.port not in (None, 443)
            or any(ord(c) <= 32 or c == chr(92) for c in url)):
        raise ValueError("Only APKMirror URLs are allowed.")
    return url


def _validate_apk_file(path: str, min_size_bytes: int = MIN_APK_SIZE_BYTES) -> None:
    """Ensure the file is a real ZIP/APK and not a tiny or truncated download."""
    if not os.path.isfile(path):
        raise FileNotFoundError(f"APK not found: {path}")
    size = os.path.getsize(path)
    if size > MAX_DOWNLOAD_BYTES or size < min_size_bytes:
        raise ValueError(f"Downloaded APK outside size limits: {size} bytes (< {min_size_bytes})")
    if not zipfile.is_zipfile(path):
        raise ValueError(f"Downloaded file is not a valid ZIP/APK: {path}")

    try:
        with zipfile.ZipFile(path, "r") as zf:
            names = zf.namelist()
            if not names:
                raise ValueError("APK archive is empty.")
            if "AndroidManifest.xml" not in names:
                raise ValueError("APK archive does not look like an Android APK.")
    except zipfile.BadZipFile as exc:
        raise ValueError(f"Downloaded APK is corrupted: {exc}") from exc


def select(links, version):
    releases = {}
    for link in links:
        match = re.search(r'/apk/google-inc/photos/google-photos-(\d+-\d+-\d+-\d+)-', link)
        if match and 'bundle' not in link and 'android-apk-download/' in link:
            v = match[1].replace('-', '.')
            releases.setdefault(v, link.split('#')[0])
    if releases:
        latest = max(releases, key=lambda s: tuple(map(int, s.split('.'))))
        print('Newest catalog version:', latest)
        if not version:
            version = latest
    return releases.get(version)


def visit(page, url):
    page.goto(_validate_direct_url(url), wait_until='domcontentloaded', timeout=60000)
    page.wait_for_function("() => !document.title.includes('Just a moment')", timeout=30000)
    page.wait_for_timeout(2000)
    _validate_direct_url(page.url)
    return page.locator('a[href]').evaluate_all('(links) => links.map(a => a.href)')


def download(page, version, direct, output):
    if direct:
        url = _validate_direct_url(direct)
    else:
        if version == "8.3.0.1032258758":
            url = ("https://www.apkmirror.com/apk/google-inc/photos/google-photos-8-3-0-1032258758-release/"
                   "google-photos-8-3-0-1032258758-3-android-apk-download/")
        else:
            url = select(visit(page, DEFAULT_VARIANT_URL), version)
        if not url:
            raise ValueError('No matching standalone APK in catalog. Use manual APKMirror URL.')
        visit(page, url)
        button = page.locator('a[href]').filter(has_text=re.compile(r'^\s*Download APK\b', re.I)).first
        url = urllib.parse.urljoin(page.url, button.get_attribute('href', timeout=10000))
        if 'download.php' not in url and 'key=' not in url:
            links = visit(page, url)
            url = next(x for x in links if 'download.php' in x or 'key=' in x)
    with page.expect_download(timeout=300000) as pending:
        page.evaluate('(url) => { window.location.href = url }', _validate_direct_url(url))
    pending.value.save_as(output)
    _validate_apk_file(output)


def main():
    from playwright.sync_api import sync_playwright

    parser = argparse.ArgumentParser()
    parser.add_argument('--direct-url', default='')
    parser.add_argument('--version', default='')
    parser.add_argument('--output', default='base.apk')
    args = parser.parse_args()
    if args.direct_url:
        _validate_direct_url(args.direct_url)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        for attempt in range(3):
            page = browser.new_page(user_agent=HEADERS['User-Agent'], locale='en-US', accept_downloads=True)
            try:
                download(page, args.version, args.direct_url, args.output)
                return
            except Exception as err:
                print('APKMirror attempt', attempt + 1, 'failed:', type(err).__name__)
                if attempt == 2:
                    raise
                time.sleep(10 * (attempt + 1))
            finally:
                page.close()


if __name__ == '__main__':
    main()
