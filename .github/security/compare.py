"""Enforce the audited v1.2.1 differences and emit only rebuilt entries."""
from hashlib import sha256
from pathlib import Path
import re
import sys
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

# The two exact extension hashes were compared with Android dexdump.
# The published SafeOffloadVerifier uses 200, source commit 538fcc3 uses 20.
PUBLISHED_DEX = 'c05614d3657a9411c450eef465c917365fd6ccc85663e95733e24c65245b074a'
REBUILT_DEX = '780ab9e808c3164511eda6da1425ca4779134b0dbb96cb4ddb465d7cbd1c460f'


def entries(path):
    with ZipFile(path) as z:
        files = [i for i in z.infolist() if not i.is_dir()]
        if len({i.filename for i in files}) != len(files):
            raise ValueError('Duplicate archive entries')
        if sum(i.file_size for i in files) > 256*1024**2:
            raise ValueError('Unexpected archive size')
        return {i.filename: z.read(i) for i in files}


def timestamp_only(a, b):
    pattern = rb'(?m)^Timestamp: [0-9]{13}(?=\r?$)'
    left, right = (re.subn(pattern, b'Timestamp:', data) for data in (a, b))
    return left == right and left[1] == 1


def differences(first, second):
    a, b = entries(first), entries(second)
    changed = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    print(f'{len(a)} published files, {len(b)} rebuilt files, {len(changed)} differences')
    unresolved = []
    for name in changed:
        if name in a and name in b:
            x, y = a[name], b[name]
            if name == 'META-INF/MANIFEST.MF' and timestamp_only(x, y):
                print('Manifest differs by timestamp only.')
                continue
            if name == 'extensions/shared.mpe':
                digests = sha256(x).hexdigest(), sha256(y).hexdigest()
                if digests == (PUBLISHED_DEX, REBUILT_DEX):
                    print('Known toolkit mismatch (200 vs 20). Selecting pinned source build.')
                    continue
                from dex_diff import describe
                describe(x, y)
        unresolved.append(name)
    return unresolved


if __name__ == '__main__':
    published, rebuilt = map(Path, sys.argv[1:])
    diff = differences(published, rebuilt)
    if diff:
        raise SystemExit(f'Review required for {diff[:20]}')
    contents = entries(rebuilt)
    if sha256(contents['extensions/shared.mpe']).hexdigest() != REBUILT_DEX:
        raise SystemExit('Unreviewed extension. Refusing to package.')
    # Avoid executing unchecked ZIP metadata, prepended bytes or duplicate paths.
    with ZipFile('verified.mpp', 'w') as output:
        for name, data in contents.items():
            output.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
    print('Verified source bundle SHA-256', sha256(Path('verified.mpp').read_bytes()).hexdigest())
