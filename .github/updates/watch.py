"""Read-only dependency health and release lag reporting."""
import json
import os
import re
from urllib.request import Request, urlopen
from check import retry
from provider import PROVIDERS


def latest(repo):
    req = Request(f'https://api.github.com/repos/{repo}/releases/latest')
    req.add_unredirected_header('Authorization', 'Bearer ' + os.environ['GH_TOKEN'])
    with urlopen(req, timeout=30) as response:
        release = json.load(response)
    if release['draft'] or release['prerelease']:
        raise ValueError('Expected stable release')
    return release


def version(value):
    if not re.fullmatch(r'[0-9]{1,12}(?:\.[0-9]{1,12}){2,4}', value):
        raise ValueError('Unexpected version')
    return tuple(map(int, value.split('.')))


def health():
    changes = []
    failures = []
    rows = ['| Dependency | Pinned | Latest |', '| --- | --- | --- |']
    for name, record in {**PROVIDERS, 'GmsCore': {'repo': 'ReVanced/GmsCore', 'version': '0.3.13.2.250932',
            'sha256': '62119f040d629a9cd3225f280649a464936730c6466cafb5b9dd5ded14269a65'}}.items():
        try:
            release = retry(lambda: latest(record['repo']))
            v = release['tag_name'].removeprefix('v')
            if version(v) < version(record['version']):
                raise ValueError('Upstream rollback')
            rows.append(f"| {name} | {record['version']} | {v} |")
            if v == record['version']:
                if not any(a['digest'] == 'sha256:' + record['sha256'] for a in release['assets']):
                    raise ValueError('Pinned asset changed')
                continue
            print(f'::warning::{name} {v} requires review')
            if name != 'GmsCore':
                digest, = [a['digest'] for a in release['assets'] if a['name'] == f'patches-{v}.mpp']
                if not re.fullmatch('sha256:[0-9a-f]{64}', digest):
                    raise ValueError('No digest')
                changes.append(dict(provider=name, version=v, digest=digest[7:]))
        except Exception as exc:
            print(f'::error::{name} health check failed ({type(exc).__name__})')
            failures.append(name)
    with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as out:
        print('\n'.join(rows), file=out)
    with open(os.environ['GITHUB_OUTPUT'], 'a') as out:
        print('changes=' + json.dumps(changes, separators=(',', ':')), file=out)
    if failures:
        raise SystemExit('Upstream review required')


if __name__ == '__main__':
    health()
