"""Show a bounded diagnostic when an Android extension differs."""
import difflib
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def describe(a,b):
    offsets = [i for i,(x,y) in enumerate(zip(a,b)) if x!=y and i>=32]
    groups = []
    for offset in offsets:
        if not groups or offset - groups[-1][1] > 12:
            groups.append([offset,offset])
        else:
            groups[-1][1] = offset
    print('Changed DEX regions after checksums:',len(groups))
    for start,end in groups[:12]:
        print('region',start,end, *(repr(buf[start-8:min(start+85,end+9)]) for buf in (a,b)))
    with TemporaryDirectory() as tmp:
        tool = Path(os.environ['ANDROID_HOME'])/'build-tools/37.0.0/dexdump'
        path = Path(tmp)/'shared.dex'
        def dump(data):
            path.write_bytes(data)
            result = subprocess.check_output([tool, '-d', path])
            return result.decode(errors='replace').splitlines()
        left,right = dump(a),dump(b)
        print('Disassembly identical:',left == right)
        for i,line in enumerate(difflib.unified_diff(left,right,n=1)):
            if i >= 36:
                break
            print('dex',repr(line[:200]))
