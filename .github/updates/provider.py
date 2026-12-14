"""Evaluate a fixed provider bundle on a disposable, read-only worker."""
from pathlib import Path
import subprocess
import hashlib
import os
import re
import json
import sys
import zipfile

PROVIDERS = json.loads(Path(__file__).with_name('providers.json').read_text())
OPTIONS = {
    'kazexor': ['-e', 'GmsCore / MicroG-RE support', '-OmicrogVariant=microg_re',
                '-e', 'Install beside stock Photos (Clone)', '-OclonePackageName=app.morphe.android.apps.photos',
                '-e', 'Spoof Pixel device profile'],
    'kasimeka': ['-e', 'GmsCore support', '-Opackage-name=app.morphe.android.apps.photos', '-e', 'Unlimited backup'],
    'devanced': ['-e', 'GmsCore support', '-e', 'Spoof features'],
}


EXTRAS = {
    'kazexor': ['AMOLED pure black dark theme', 'Custom Photos timeline folder filter',
                'Storage hygiene, duplicate & heavy-video cleaner'],
    'kasimeka': ['AMOLED dark theme', 'Timeline folder filter', 'Storage toolkit'],
}


def options(name):
    result = OPTIONS[name].copy()
    if os.environ.get('EXTRAS') == 'true':
        if name not in EXTRAS:
            raise ValueError('Provider does not supply all optional features')
        for feature in EXTRAS[name]:
            result.extend(['-e', feature])
    return result


def fetch(name):
    record = PROVIDERS[name].copy()
    if preview := os.environ.get('PREVIEW_VERSION'):
        if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', preview):
            raise ValueError('Unexpected preview tag')
        record.update(version=preview, sha256=os.environ['PREVIEW_DIGEST'])
    v = record['version']
    url = f"https://github.com/{record['repo']}/releases/download/v{v}/patches-{v}.mpp"
    subprocess.run(['curl', '-fsSL', '--proto', '=https', '--retry', '3', url, '-o', 'provider.mpp'], check=True)
    if hashlib.sha256(Path('provider.mpp').read_bytes()).hexdigest() != record['sha256']:
        raise ValueError('Provider bundle changed')


def check_applied(name, log):
    applied = {line.split('INFO: Applied: ', 1)[1].strip() for line in log.splitlines()
               if 'INFO: Applied: ' in line}
    flags = options(name)
    required = {flags[i+1] for i, flag in enumerate(flags) if flag == '-e'}
    if required - applied:
        raise ValueError(f'Missing required patches: {sorted(required - applied)}')


def check_gms(path):
    with zipfile.ZipFile(path) as apk:
        for name in apk.namelist():
            if name.startswith('classes') and name.endswith('.dex'):
                if b'app.revanced.android.gms' in apk.read(name):
                    print('Found ReVanced GmsCore package reference in', name)
                    return
    raise ValueError('Missing GmsCore package reference')


if __name__ == '__main__':
    name = sys.argv[1]
    if sys.argv[2] == 'fetch':
        fetch(name)
        if name != 'kasimeka':
            repo = PROVIDERS[name]['repo']
            subprocess.run(['gh','attestation','verify','provider.mpp','--repo',repo,
                            '--signer-workflow',repo+'/.github/workflows/release.yml'], check=True)
        sys.exit(0)
    if sys.argv[2] != 'patch':
        raise ValueError('Unknown command')
    run = subprocess.run(['java', '-Xmx5g', '-jar', 'cli.jar', 'patch', '-p', 'provider.mpp',
                    '--exclusive', *options(name), '--unsigned', '-o', 'patched.apk', 'base.apk'], stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, text=True)
    print(run.stdout)
    run.check_returncode()
    check_applied(name, run.stdout)
    check_gms('patched.apk')
