"""Compare uncompressed ZIP entries as well as full release hashes."""
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile


def entries(path):
    with ZipFile(path) as z:
        files = [i for i in z.infolist() if not i.is_dir()]
        if len({i.filename for i in files}) != len(files):
            raise ValueError("Duplicate archive entries")
        return {i.filename: sha256(z.read(i)).hexdigest() for i in files}


def compare(first, second):
    a, b = entries(first), entries(second)
    for path in (first, second):
        print(path.name, sha256(path.read_bytes()).hexdigest())
    different = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    print(f"{len(a)} published files, {len(b)} rebuilt files, {len(different)} differences")
    for name in different[:40]:
        print(repr(name), a.get(name, "missing"), b.get(name, "missing"))
    if different:
        raise SystemExit("Archive contents differ. Review before trusting a new pin.")


if __name__ == '__main__':
    published, rebuilt = map(Path, sys.argv[1:])
    compare(published, rebuilt)
