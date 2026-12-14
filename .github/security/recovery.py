"""Keep the verified public release as Latest when a new release fails validation."""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = 'repos/sridharstreaks/GPhotos-Mod/releases'
NAMES = ('SIGNER.txt', 'SHA256SUMS')


def api(path, *args):
    return json.loads(subprocess.check_output(['gh', 'api', ROOT + path, *args]))


def hashes(release):
    return {a['name']: a.get('digest') for a in release['assets']}


def expected(tag):
    if not re.fullmatch(r'v[0-9]+(?:\.[0-9]+){3}(?:-r[1-9][0-9]*)?', tag):
        raise ValueError('Unexpected tag format')
    tag = tag.split("-r")[0]
    return {name: 'sha256:' + hashlib.sha256(Path(name).read_bytes()).hexdigest()
            for name in (*NAMES, f'streaks-gphotos-{tag}.apk')}


def restore(previous):
    # Re-read asset identities to avoid promoting a changed release.
    current = api('/' + str(previous['id']))
    if current['draft'] or current['prerelease'] or hashes(current) != previous['assets']:
        raise ValueError('Recovery release has changed')
    api('/' + str(previous['id']), '--method', 'PATCH', '-f', 'make_latest=true')
    if api('/latest')['id'] != previous['id']:
        raise ValueError('Latest release did not change')
    print('Restored Latest to', current['tag_name'])


def snapshot():
    latest = api('/latest')
    pin = json.loads(Path('.github/security/recovery.json').read_text())
    if latest['id'] == pin['id'] and hashes(latest) == pin['assets']:
        return pin
    # Later releases must have a verified build attestation before serving as fallback.
    tag = latest['tag_name']
    if not re.fullmatch(r'v[0-9]+(?:\.[0-9]+){3}(?:-r[1-9][0-9]*)?', tag):
        raise ValueError('Refusing unknown fallback tag')
    name = 'streaks-gphotos-' + tag.split('-r')[0] + '.apk'
    path = Path(os.environ['RUNNER_TEMP']) / name
    subprocess.run(['gh', 'release', 'download', tag, '--pattern', name, '--output', path], check=True)
    if hashes(latest).get(name) != 'sha256:' + hashlib.sha256(path.read_bytes()).hexdigest():
        raise ValueError('Fallback digest mismatch')
    subprocess.run(['gh', 'attestation', 'verify', path, '--repo', 'sridharstreaks/GPhotos-Mod',
                    '--signer-workflow', 'sridharstreaks/GPhotos-Mod/.github/workflows/build_and_patch.yml'], check=True)
    return {'id': latest['id'], 'assets': hashes(latest)}


def publish(tag):
    wanted = expected(tag)
    previous = snapshot()
    if os.environ.get('PREVIOUS') and api('/latest')['tag_name'] != os.environ['PREVIOUS']:
        raise ValueError('Latest changed after upgrade test')
    provider = os.environ.get('PROVIDER', 'kasimeka')
    sources = json.loads(Path('.github/updates/providers.json').read_text())
    selected = sources[provider]
    patch_version = os.environ.get('PATCH_VERSION', selected['version'])
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', patch_version):
        raise ValueError('Unexpected patch version')
    notes = (f"Unofficial standalone package. Requires ReVanced GmsCore. "
             f"Patch source: https://github.com/{selected['repo']} v{patch_version}. "
             "See README for verification and limitations.")
    subprocess.run(['gh', 'release', 'create', tag, *wanted.keys(), '--target', os.environ['GITHUB_SHA'],
                    '--latest=false', '--title', 'streaks-gphotos ' + tag,
                    '--notes', notes], check=True)
    for attempt in range(4):
        release = api('/tags/' + tag)
        if hashes(release) == wanted:
            break
        time.sleep(3)
    if hashes(release) != wanted:
        if api('/latest')['id'] == release['id']:
            restore(previous)
        raise ValueError('Upload did not match the verified files')
    if api('/latest')['id'] not in {previous['id'], release['id']}:
        raise ValueError('Another release changed Latest during publication')
    try:
        api('/' + str(release['id']), '--method', 'PATCH', '-f', 'make_latest=true')
        current = api('/latest')
        if current['id'] != release['id'] or hashes(current) != wanted:
            raise ValueError('Post-promotion verification failed')
    except Exception:
        if api('/latest')['id'] == release['id']:
            restore(previous)
        raise


if __name__ == '__main__':
    if sys.argv[1] == 'restore':
        restore(json.loads(Path('.github/security/recovery.json').read_text()))
    else:
        publish(os.environ['TAG'])
