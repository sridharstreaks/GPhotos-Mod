"""Select an upstream bundle only after a matching independent main preview."""
import json
import os
import re
from urllib.request import Request, urlopen
from provider import PROVIDERS
from watch import version

ROOT = 'sridharstreaks/GPhotos-Mod'


def api(path):
    request = Request('https://api.github.com/repos/' + path)
    request.add_unredirected_header('Authorization', 'Bearer ' + os.environ['GH_TOKEN'])
    with urlopen(request, timeout=25) as response:
        return json.load(response)


def validate(record):
    name = record['provider']
    pin = PROVIDERS[name]
    candidate = version(record['version'])
    old = version(pin['version'])
    if name not in ('devanced', 'kazexor') or len(candidate) != 3 or candidate[0] != old[0] or candidate <= old:
        raise ValueError('Requires manual provider review')
    if not re.fullmatch('[0-9a-f]{64}',record['digest']):
        raise ValueError('Bad provider digest')
    return pin


def proof(record, photos):
    validate(record)
    if len(version(photos)) != 4:
        raise ValueError('Unexpected Photos version')
    return 'eligible ' + ' '.join([record['provider'],record['version'],record['digest'],photos])


def receipts():
    # Use GitHub's job metadata, never untrusted files or log contents.
    sha = os.environ['GITHUB_SHA']
    listing = api(ROOT + '/actions/workflows/preview.yml/runs?branch=main&status=success&per_page=10')
    for run in listing['workflow_runs']:
        if (run['head_sha'] != sha or run['head_branch'] != 'main' or
                run['event'] not in ('schedule', 'workflow_dispatch') or
                run['head_repository']['full_name'] != ROOT or run['conclusion'] != 'success'):
            continue
        jobs = api(f"{ROOT}/actions/runs/{int(run['id'])}/jobs?per_page=100")['jobs']
        return {job['name'] for job in jobs if job['conclusion'] == 'success'}
    return set()


def plan(changes, photos, verified):
    result = {name: {'provider':name} for name in PROVIDERS}
    for record in changes:
        if record['provider'] == 'kasimeka':
            continue
        try:
            accepted = proof(record, photos) in verified
        except ValueError:
            continue
        if accepted:
            result[record['provider']] = record
    return list(result.values())


def source(record):
    pin = validate(record)
    repo = pin['repo']
    commit = api(repo + '/commits/v' + record['version'])['sha']
    if not re.fullmatch('[0-9a-f]{40}', commit):
        raise ValueError('Bad commit ID')
    diff = api(repo + '/compare/' + pin['commit'] + '...' + commit)
    if diff['status'] != 'ahead' or diff['merge_base_commit']['sha'] != pin['commit']:
        raise ValueError('Unrelated upstream history')
    files = diff['files']
    if not 0 < len(files) < 300:
        raise ValueError('Incomplete upstream diff')
    for item in files:
        for key in ('filename','previous_filename'):
            path = item.get(key, '')
            if not path:
                continue
            if path == 'gradle.properties':
                lines = [line[1:] for line in item.get('patch','').splitlines() if line.startswith(('+','-'))]
                if len(lines) == 2 and all(re.fullmatch(r'version\s*=\s*[0-9.]+',x) for x in lines):
                    continue
            if path in ('README.md','CHANGELOG.md','PATCHES.md','patches-list.json'):
                continue
            if path.startswith(('patches/src/', 'extensions/')) and path.endswith(('.kt','.java','.xml','.png','.webp','.json')):
                continue
            raise ValueError('Build or non-source changes require review')
    return repo,commit


if __name__ == '__main__':
    changes = json.loads(os.environ['CHANGES'] or '[]')
    photos = os.environ['PHOTOS']
    mode = os.environ['MODE']
    if mode == 'source':
        selected, = [r for r in changes if r['provider'] == os.environ['SELECTED']]
        repo,commit = source(selected)
        values = dict(repository=repo,commit=commit,version=selected['version'],digest=selected['digest'],
                      proof=proof(selected,photos))
    elif mode == 'plan':
        verified = set()
        if changes:
            try:
                verified = receipts()
            except (OSError, ValueError, KeyError):
                print('::warning::No verifiable preview. Retaining repository pins.')
        matrix = plan(changes, photos, verified)
        values = dict(matrix=json.dumps(matrix,separators=(',',':')))
        for item in matrix:
            name = item['provider']
            values[name] = item.get('version',PROVIDERS[name]['version'])
            print(name, values[name])
    else:
        raise ValueError('Unknown selection mode')
    with open(os.environ['GITHUB_OUTPUT'],'a') as out:
        for key,value in values.items():
            print(f'{key}={value}',file=out)
