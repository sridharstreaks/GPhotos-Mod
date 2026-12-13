"""Compare uncompressed archive contents, descending into extension APKs."""
from hashlib import sha256
from pathlib import Path
from io import BytesIO
import difflib
import sys
from zipfile import ZipFile, is_zipfile


def entries(path):
    with ZipFile(path) as z:
        files = [i for i in z.infolist() if not i.is_dir()]
        if len({i.filename for i in files}) != len(files):
            raise ValueError("Duplicate archive entries")
        if sum(i.file_size for i in files) > 256*1024**2:
            raise ValueError("Unexpected archive size")
        return {i.filename: z.read(i) for i in files}


def differences(first, second, nested=False):
    a, b = entries(first), entries(second)
    different = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    print(f"{len(a)} published files, {len(b)} rebuilt files, {len(different)} differences")
    unresolved = []
    for name in different:
        if name not in a or name not in b:
            unresolved.append(name)
            continue
        x, y = a[name], b[name]
        print(repr(name), len(x), len(y), sha256(x).hexdigest(), sha256(y).hexdigest())
        if name == 'META-INF/MANIFEST.MF':
            for line in difflib.unified_diff(x.decode().splitlines(), y.decode().splitlines(), n=0):
                print('manifest', repr(line[:170]))
        if x.startswith(b'dex\n') and y.startswith(b'dex\n'):
            from dex_diff import describe
            describe(x,y)
        if not nested and name.endswith('.mpe') and all(is_zipfile(BytesIO(d)) for d in (x, y)):
            unresolved.extend(differences(BytesIO(x), BytesIO(y), True))
            continue
        print('header', x[:16].hex(), y[:16].hex(), 'changed bytes', sum(i!=j for i,j in zip(x,y)))
        unresolved.append(name)
    return unresolved


if __name__ == '__main__':
    published, rebuilt = map(Path, sys.argv[1:])
    for path in (published, rebuilt):
        print(path.name, sha256(path.read_bytes()).hexdigest())
    diff = differences(published, rebuilt)
    if diff:
        raise SystemExit(f"Review required for {diff[:20]}")
