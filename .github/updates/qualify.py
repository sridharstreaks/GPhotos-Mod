"""Independent checks on a fresh runner before any access to the signing key."""
from pathlib import Path
import os
import re
import subprocess
import sys
from provider import PROVIDERS, check_gms
from watch import latest, version

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from verify import verify
from audit import compare, manifest, libraries, ANDROID


def from_tag(tag):
    if not re.fullmatch(r'v[0-9]+(?:\.[0-9]+){3}(?:-r[1-9][0-9]*)?', tag):
        raise ValueError('Unexpected release tag')
    return tag.split('-r')[0][1:]


def check():
    target = os.environ['VERSION']
    provider = os.environ['PROVIDER']
    if provider not in PROVIDERS or len(version(target)) != 4:
        raise ValueError('Invalid candidate')
    if verify('base.apk', 'stock') != target or verify('aligned.apk', 'unsigned', 'base.apk') != target:
        raise ValueError('Version mismatch')
    before, after = manifest('base.apk'), manifest('aligned.apk')
    compare(before, after)
    if libraries('base.apk') != libraries('aligned.apk'):
        raise ValueError('Native library change')
    if before.get(ANDROID+'versionCode') != after.get(ANDROID+'versionCode'):
        raise ValueError('Changed Android version code')
    check_gms('aligned.apk')
    old = latest('sridharstreaks/GPhotos-Mod')
    current = from_tag(old['tag_name'])
    if version(target) < version(current):
        raise ValueError('Refusing downgrade')
    if version(target) == version(current):
        print('Current version already published')
        return
    name = f'streaks-gphotos-v{current}.apk'
    subprocess.run(['gh','release','download',old['tag_name'],'-p',name,'-O','previous.apk'],check=True)
    if verify('previous.apk','release') != current:
        raise ValueError('Unrecognized previous APK')
    if int(after.attrib[ANDROID+'versionCode']) <= int(manifest('previous.apk').attrib[ANDROID+'versionCode']):
        raise ValueError('Android version code did not increase')
    with open(os.environ['GITHUB_OUTPUT'],'a') as out:
        print('ready=true',file=out)
        print('previous='+old['tag_name'],file=out)


if __name__ == '__main__':
    check()
