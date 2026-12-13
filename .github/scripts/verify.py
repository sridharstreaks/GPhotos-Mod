"""Check the real APK before patching and again on the isolated signing runner."""
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

STOCK = "com.google.android.apps.photos"
MOD = "app.morphe.android.apps.photos"
RELEASE_CERT = 'e59c7e9172ac0d4eeac9275f325c244d5384d68918d165a049f43467ceafb267'
GOOGLE_CERT = "3d7a1223019aa39d9ea0e3436ab7c0896bfb4fb679f4de5fe7c23f326c8f994a"


def identity(badging, stock):
    package = re.search(r"^package: name='([^']+)' .*?versionName='([^']+)'", badging, re.M)
    if not package or package[1] != (STOCK if stock else MOD):
        raise ValueError("Unexpected package ID or badging")
    if not re.fullmatch(r'\d+(?:\.\d+){3}', package[2], re.ASCII):
        raise ValueError("Unexpected Photos version")
    if not stock and not re.search(r"^(?:application-label:|application: label=)'streaks-gphotos'", badging, re.M):
        raise ValueError("Missing custom app label")
    return package[2]


GOOGLE_ROTATED = '5aad2bee6db95d17e05a08d7d1e64c10a1511879154483916b6ae6c7fd9cb0c6'


def signer(report, stock=False):
    # SDK 37 reports one certificate per signature scheme and SDK range.
    # Source stamps identify the distributor, not the installed application's key.
    certs = []
    for line in report.splitlines():
        if 'certificate SHA-256 digest:' not in line or line.strip().startswith('Source Stamp'):
            continue
        match = re.fullmatch(r'(?:V[0-9.]+ )?Signer[^\n]*? certificate SHA-256 digest: ([0-9a-fA-F]{64})', line.strip())
        if not match:
            raise ValueError('Unexpected signer report')
        certs.append(match[1].lower())
    if stock:
        if GOOGLE_CERT not in certs or set(certs) - {GOOGLE_CERT, GOOGLE_ROTATED}:
            raise ValueError('Unexpected Google Photos certificate')
    elif len(set(certs)) != 1:
        raise ValueError('Expected one release key')
    return ', '.join(sorted(set(certs)))


ICONS = ('adaptiveproduct_photos_2025_foreground_color_108',
         'product_logo_photos_2025_launcher_color_48',
         'product_logo_photos_2025_round_launcher_color_48')


def launcher_files(path, names):
    # Release APKs often have shortened ZIP paths. Follow their resource table.
    targets = {name: icon for name in names for icon in ICONS if name.endswith('/' + icon + '.png')}
    if all(list(targets.values()).count(icon) >= 5 for icon in ICONS):
        return targets
    cmd = [Path(os.environ['TOOLS'])/'aapt2', 'dump', 'resources', str(path)]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True, errors='replace') as proc:
        icon = None
        for line in proc.stdout:
            if 'resource 0x' in line:
                icon = next((key for key in ICONS if '/' + key in line), None)
                if icon:
                    print(line.strip(), file=sys.stderr)
            elif icon and '(file)' in line:
                print(line.strip(), file=sys.stderr)
                name = line.split('(file)', 1)[1].split()[0]
                if name in names and name.endswith('.png'):
                    targets[name] = icon
        if proc.wait():
            raise ValueError('Cannot read compiled launcher resources')
    return targets


BLOCKED = {'android.permission.MANAGE_EXTERNAL_STORAGE',
           'android.permission.REQUEST_INSTALL_PACKAGES'}


def permissions(sdk, path):
    report = subprocess.check_output([sdk/'aapt', 'dump', 'permissions', path], text=True)
    names = set(re.findall(r"uses-permission[^:]*: name='([^']+)'", report))
    if 'android.permission.INTERNET' not in names:
        raise ValueError('Could not verify Android permissions')
    return names


def check_permissions(sdk, path, base=None):
    names = permissions(sdk, path)
    if names & BLOCKED:
        raise ValueError(f'Forbidden permissions: {names & BLOCKED}')
    if base:
        added = {p for p in names - permissions(sdk, base) if p.startswith('android.permission.')}
        print('Added platform permissions:', sorted(added), file=sys.stderr)
        if added:
            raise ValueError('Unexpected platform permissions')
    print('Verified platform permissions:', sorted(p for p in names if p.startswith('android.permission.')), file=sys.stderr)


def verify(path, mode, base=None):
    sdk = Path(os.environ['TOOLS'])
    stock = mode == 'stock'
    if mode != "unsigned":
        cert = signer(subprocess.check_output([sdk/'apksigner', 'verify', '--print-certs', path], text=True), stock)
        if mode == 'release' and cert != RELEASE_CERT:
            raise ValueError("Signing identity differs from the first streaks-gphotos release")
        print("Certificate SHA-256:", cert, file=sys.stderr)
    version = identity(subprocess.check_output([sdk/'aapt', 'dump', 'badging', path], text=True), stock)
    with zipfile.ZipFile(path) as apk:
        names = apk.namelist()
        if len(set(names)) != len(names) or not {'AndroidManifest.xml','classes.dex','resources.arsc'} <= set(names):
            raise ValueError('Duplicate or missing APK entries')
        if not stock:
            check_permissions(sdk, path, base)
            if apk.getinfo('resources.arsc').compress_type != zipfile.ZIP_STORED:
                raise ValueError('Compressed resources')
            targets = launcher_files(path, names)
            for icon in ICONS:
                matches = [n for n, key in targets.items() if key == icon]
                if len(matches) < 5 or any(b'streaks-gphotos' not in apk.read(n) for n in matches):
                    raise ValueError('Missing branded launcher assets: ' + icon)
    return version


if __name__ == '__main__':
    print(verify(*sys.argv[1:]))
