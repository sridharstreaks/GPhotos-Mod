"""Evaluate a fixed provider bundle on a disposable, read-only worker."""
from pathlib import Path
import subprocess
import hashlib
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


def fetch(name):
    record = PROVIDERS[name]
    v = record['version']
    url = f"https://github.com/{record['repo']}/releases/download/v{v}/patches-{v}.mpp"
    subprocess.run(['curl', '-fsSL', '--proto', '=https', '--retry', '3', url, '-o', 'provider.mpp'], check=True)
    if hashlib.sha256(Path('provider.mpp').read_bytes()).hexdigest() != record['sha256']:
        raise ValueError('Provider bundle changed')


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
    fetch(name)
    subprocess.run(['java', '-Xmx5g', '-jar', 'cli.jar', 'patch', '-p', 'provider.mpp',
                    '--exclusive', *OPTIONS[name], '--unsigned', '-o', 'patched.apk', 'base.apk'], check=True)
    check_gms('patched.apk')
