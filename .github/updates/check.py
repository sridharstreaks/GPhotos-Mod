"""Report candidates only. Never execute upstream patches or change release pins."""
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from download_apk import DEFAULT_VARIANT_URL, HEADERS, select, visit


def pins():
    build = (ROOT / 'workflows/build_and_patch.yml').read_text()
    source = (ROOT / 'workflows/source-check.yml').read_text()
    return {
        'Community patches': re.search(r'kasimeka/morphe-patches/releases/download/v([\d.]+)/', source)[1],
        'Morphe Desktop': re.search(r'MorpheApp/morphe-desktop/releases/download/v([\d.]+)/', build)[1],
        'Google Photos': re.search(r"SUPPORTED: '([\d.]+)'", build)[1],
    }


def release(repo):
    request = Request(f'https://api.github.com/repos/{repo}/releases/latest')
    if token := os.environ.get('GH_TOKEN'):
        request.add_unredirected_header('Authorization', f'Bearer {token}')
    with urlopen(request, timeout=25) as response:
        data = json.load(response)
    if data['draft'] or data['prerelease']:
        raise ValueError('Expected stable release')
    return data['tag_name'].removeprefix('v')


def lag(links, current):
    # APKMirror lists multiple builds per minor release. Count distinct releases.
    baseline = tuple(map(int, current.split('.')[:2]))
    return len({tuple(map(int, m.groups())) for link in links
                if 'android-apk-download/' in link and 'bundle' not in link
                and (m := re.search(r'/google-photos-([0-9]+)-([0-9]+)-', link))
                and tuple(map(int, m.groups())) > baseline})


def photos():
    live = release('sridharstreaks/GPhotos-Mod').split('-r')[0]
    if not re.fullmatch(r'[0-9]+(?:\.[0-9]+){3}', live):
        raise ValueError('Unexpected current release')
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = pw.chromium.launch(env={k: v for k, v in os.environ.items() if k != 'GH_TOKEN'})
        page = browser.new_page(user_agent=HEADERS['User-Agent'], locale='en-US')
        links = visit(page, DEFAULT_VARIANT_URL)
        behind = lag(links, live)
        print(f'Published Photos {live}. Newer minor versions visible: {behind}')
        if behind > 2:
            print('::warning::More than two Photos releases behind. Check provider failures.')
        link = select(links, '')
        if not link:
            raise ValueError('No standalone APK found')
        return re.search(r'/google-photos-(\d+-\d+-\d+-\d+)-', link)[1].replace('-', '.')


def compare(pin, latest):
    def parts(value):
        if not re.fullmatch(r'[0-9]{1,12}(?:\.[0-9]{1,12}){2,3}', value):
            raise ValueError('Invalid version')
        return tuple(map(int, value.split('.')))
    current, candidate = parts(pin), parts(latest)
    if len(current) != len(candidate) or candidate < current:
        raise ValueError('Inconsistent catalog')
    return 'Review' if candidate > current else 'Current'


def retry(reader):
    for attempt in range(3):
        try:
            return reader()
        except Exception as exc:
            if attempt == 2:
                raise
            print('Retrying lookup', type(exc).__name__, getattr(exc, 'code', ''))
            time.sleep(5 * (attempt + 1))


def fallback():
    # The tested floor can be reused if discovery is unavailable. Still check
    # Google certificates, version code, all provider pins and all device gates.
    live = release('sridharstreaks/GPhotos-Mod').split('-r')[0]
    tested = '8.4.0.1038368332'
    if not re.fullmatch(r'[0-9]+(?:\.[0-9]+){3}', live):
        raise ValueError('Invalid published version')
    return max((live, tested), key=lambda v: tuple(map(int, v.split('.'))))


def main():
    readers = {
        'Community patches': lambda: release('kasimeka/morphe-patches'),
        'Morphe Desktop': lambda: release('MorpheApp/morphe-desktop'),
        'Google Photos': photos,
    }
    lines = ['## Upstream versions', '', '| Component | Pinned | Latest observed | Status |',
             '| --- | --- | --- | --- |']
    failed = False
    for name, pin in pins().items():
        try:
            try:
                version = retry(readers[name])
                status = compare(pin, version)
            except Exception:
                if name != 'Google Photos' or os.getenv('ALLOW_TESTED_FALLBACK') != 'true':
                    raise
                version = fallback()
                status = 'Review'
                print('::warning::Photos discovery unavailable. Using last tested version. Latest is unknown.')
                lines.append('| Photos catalog | — | Unknown | Retry next run |')
            if status == 'Review':
                if name == 'Google Photos' and 'GITHUB_OUTPUT' in os.environ:
                    with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
                        output.write(f'candidate={version}\n')
                print(f'::warning::{name} {version} available for compatibility review')
        except Exception as exc:
            failed = True
            version, status = 'Unknown', 'Check failed'
            print(f'::error::{name} lookup failed ({type(exc).__name__})')
        lines.append(f'| {name} | {pin} | {version} | {status} |')
    lines.extend(['', 'The Photos catalog lists standalone APKs. Availability does not establish patch compatibility. No release changes were made.'])
    report = '\n'.join(lines) + '\n'
    print(report)
    if 'GITHUB_STEP_SUMMARY' in os.environ:
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as summary:
            summary.write(report)
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())
