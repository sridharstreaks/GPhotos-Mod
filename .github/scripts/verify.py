"""Check the real APK before patching and again on the isolated signing runner."""
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

STOCK = "com.google.android.apps.photos"
MOD = "app.morphe.android.apps.photos"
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


def signer(report):
    certs = re.findall(r'^\s*Signer[^\n]*? certificate SHA-256 digest:\s*([0-9a-f]{64})\s*$',
                       report, re.M | re.I)
    if len(certs) != 1:
        print("Signer diagnostics:", [line for line in report.splitlines()
                                      if 'SHA-256' in line], file=sys.stderr)
        raise ValueError("Expected exactly one APK signer")
    return certs[0].lower()


def verify(path, mode):
    sdk = Path(os.environ['TOOLS'])
    stock = mode == 'stock'
    if mode != "unsigned":
        cert = signer(subprocess.check_output([sdk/'apksigner', 'verify', '--print-certs', path], text=True))
        if stock and cert != GOOGLE_CERT:
            raise ValueError("Unexpected Google Photos certificate")
        print("Certificate SHA-256:", cert, file=sys.stderr)
    version = identity(subprocess.check_output([sdk/'aapt', 'dump', 'badging', path], text=True), stock)
    with zipfile.ZipFile(path) as apk:
        names = apk.namelist()
        if len(set(names)) != len(names) or not {'AndroidManifest.xml','classes.dex','resources.arsc'} <= set(names):
            raise ValueError('Duplicate or missing APK entries')
        if not stock:
            if apk.getinfo('resources.arsc').compress_type != zipfile.ZIP_STORED:
                raise ValueError('Compressed resources')
            for icon in ('adaptiveproduct_photos_2025_foreground_color_108',
                         'product_logo_photos_2025_launcher_color_48',
                         'product_logo_photos_2025_round_launcher_color_48'):
                matches = [n for n in names if n.endswith('/' + icon + '.png')]
                if len(matches) < 5 or any(b'streaks-gphotos' not in apk.read(n) for n in matches):
                    raise ValueError('Missing branded launcher assets: ' + icon)
    return version


if __name__ == '__main__':
    print(verify(sys.argv[1], sys.argv[2]))
