"""Set app and launcher labels without provider-specific launcher aliases."""
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import repack_apk


def label(raw):
    data = bytearray(raw)
    def u32(i):
        return struct.unpack_from('<I', data, i)[0]
    def put(i, value):
        struct.pack_into('<I', data, i, value)
    pool = 8
    kind, header, size, count, styles, flags, start, styled = struct.unpack_from('<HH6I', data, pool)
    if kind != 1 or header != 28 or styles or styled or start != header + count * 4:
        raise ValueError('Unsupported manifest pool')
    label = 'streaks-gphotos'
    utf8 = flags & 256
    item = (bytes([len(label)] * 2) + label.encode() + b'\0' if utf8 else
            struct.pack('<H', len(label)) + label.encode('utf-16le') + b'\0\0')
    item += bytes(-len(item) % 4)
    def string(i):
        if i >= count:
            raise ValueError('Bad index')
        p = pool + start + u32(pool + header + i * 4)
        if utf8:
            for _ in range(2):
                p += 2 if data[p] & 128 else 1
            return data[p:data.index(0, p)].decode()
        n = struct.unpack_from('<H', data, p)[0]
        return data[p+2:p+2+n*2].decode('utf-16le')
    pos = pool + size
    found = False
    while pos < len(data):
        kind, h, length = struct.unpack_from('<HHI', data, pos)
        if length < max(h, 8) or pos + length > len(data):
            raise ValueError('Bad XML chunk')
        if kind == 0x102:
            ext = pos + h
            tag = string(u32(ext+4))
            if tag in ('application', 'activity', 'activity-alias'):
                offset, stride, n = struct.unpack_from('<HHH', data, ext+8)
                for i in range(n):
                    a = ext + offset + stride * i
                    if string(u32(a+4)) == 'label':
                        found |= tag == 'application'
                        struct.pack_into('<IHBBI', data, a+8, count, 8, 0, 3, count)
        pos += length
    if not found:
        raise ValueError('Missing application label')
    data[pool+size:pool+size] = item
    data[pool+start:pool+start] = struct.pack('<I', size-start)
    put(4, len(data))
    put(pool+4, size+4+len(item))
    put(pool+8, count+1)
    put(pool+16, flags & ~1)
    put(pool+20, start+4)
    return bytes(data)


if __name__ == '__main__':
    restrict = repack_apk.restrict_manifest
    repack_apk.restrict_manifest = lambda raw: label(restrict(raw))
    repack_apk.repack_apk('patched.apk', 'branded.apk')
