"""Compare package security boundaries before signing. Only run on trusted inputs."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile

ANDROID = '{http://schemas.android.com/apk/res/android}'
COMPONENTS = {'provider', 'activity', 'activity-alias', 'service', 'receiver'}


def manifest(path):
    tool = Path(os.environ['ANDROID_HOME'])/'cmdline-tools/latest/bin/apkanalyzer'
    return ET.fromstring(subprocess.check_output([tool, 'manifest', 'print', path]))


def exposed(root):
    result = set()
    for child in root.find('application'):
        if child.tag not in COMPONENTS:
            continue
        flag = child.get(ANDROID + 'exported')
        if flag == 'false' or (flag is None and child.find('intent-filter') is None):
            continue
        name = child.attrib[ANDROID + 'name']
        result.add((child.tag, name))
    return result


def compare(original, patched):
    for attr in ('debuggable', 'testOnly', 'usesCleartextTraffic', 'allowBackup'):
        default = 'true' if attr == 'allowBackup' else 'false'
        value = patched.find('application').get(ANDROID + attr, default)
        previous = original.find('application').get(ANDROID + attr, default)
        if value != 'false' and (attr in ('debuggable', 'testOnly') or previous != value):
            raise ValueError('Unexpected manifest flag: ' + attr)
    added = exposed(patched) - exposed(original)
    if added:
        raise ValueError(f'New exported components: {sorted(added)}')
    if patched.find('uses-sdk').get(ANDROID+'targetSdkVersion') != original.find('uses-sdk').get(ANDROID+'targetSdkVersion'):
        raise ValueError('Target SDK changed')


def libraries(path):
    with zipfile.ZipFile(path) as apk:
        return {name: hashlib.sha256(apk.read(name)).digest() for name in apk.namelist()
                if name.endswith('.so')}


if __name__ == '__main__':
    before, after = sys.argv[1:]
    compare(manifest(before), manifest(after))
    libs = libraries(before)
    if libs != libraries(after):
        raise ValueError('Native library changes require manual review')
    print(f'No new exported components. Verified {len(libs)} unchanged native libraries.')
