"""Require the same files and content, except the build timestamp."""
from compare import entries, timestamp_only
import sys
from hashlib import sha256


def check(original, rebuilt):
    a, b = entries(original), entries(rebuilt)
    if 'classes.dex' not in a and not any(f.endswith('.class') for f in a):
        raise ValueError('No executable patch content')
    changed = []
    for name in sorted(a.keys() | b.keys()):
        if a.get(name) == b.get(name):
            continue
        if name == 'META-INF/MANIFEST.MF' and timestamp_only(a.get(name,b''), b.get(name,b'')):
            continue
        changed.append(name)
        if len(changed) <= 10:
            print('Mismatch', ascii(name)[:150], *(sha256(obj[name]).hexdigest() if name in obj else 'missing' for obj in (a,b)))
    print(len(a), 'published files,', len(b), 'rebuilt files,',len(changed),'unresolved differences')
    if changed:
        raise ValueError('Source verification failed')


if __name__ == '__main__':
    check(*sys.argv[1:])
