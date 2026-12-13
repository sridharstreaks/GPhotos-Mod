"""Replace the actual Photos launcher resources before aligning and signing."""
import io
import struct
import re
import sys
import zipfile

from verify import BLOCKED, launcher_files
from PIL import Image, ImageOps, PngImagePlugin


def restrict_manifest(data):
    """Remove selected empty uses-permission elements from Android binary XML.

    Preserve the string pool and all other chunks, so indices remain stable.
    Reject malformed chunks. The signing runner checks the result with aapt.
    """
    def integer(offset):
        return struct.unpack_from('<I', data, offset)[0]

    def string(index):
        if index >= count:
            raise ValueError('Invalid string index')
        pos = pool + integer(pool + 20) + integer(pool + header + 4 * index)
        if utf8:
            pos += 2 if data[pos] & 128 else 1
            pos += 2 if data[pos] & 128 else 1
            return data[pos:data.index(b'\0', pos)].decode('utf-8')
        length = struct.unpack_from('<H', data, pos)[0]
        if length >= 32768:
            raise ValueError('Unexpected manifest name length')
        return data[pos+2:pos+2+length*2].decode('utf-16-le')

    if data[:4] != b'\x03\x00\x08\x00' or integer(4) != len(data):
        raise ValueError('Expected Android binary XML')
    pool = 8
    kind, header = struct.unpack_from('<HH', data, pool)
    if kind != 1:
        raise ValueError('Missing XML string pool')
    count = integer(pool + 8)
    utf8 = integer(pool + 16) & 256
    out = bytearray(data[:8])
    pos = 8
    while pos < len(data):
        kind, size, total = struct.unpack_from('<HHI', data, pos)
        if total < max(8, size) or pos + total > len(data):
            raise ValueError('Invalid XML chunk')
        original = pos
        end = pos + total
        if kind == 0x102:
            ext = pos + size
            tag = integer(ext + 4)
            if string(tag) in ('uses-permission', 'uses-permission-sdk-23'):
                start, stride, number = struct.unpack_from('<HHH', data, ext + 8)
                for i in range(number):
                    attr = ext + start + i * stride
                    if string(integer(attr + 4)) == 'name' and data[attr + 15] == 3:
                        if string(integer(attr + 16)) in BLOCKED:
                            closing, length, span = struct.unpack_from('<HHI', data, end)
                            if closing != 0x103 or span < 24 or integer(end + length + 4) != tag:
                                raise ValueError('Unexpected permission structure')
                            pos = end + span
                            break
                if pos != original:
                    continue
        out.extend(data[pos:end])
        pos = end
    struct.pack_into('<I', out, 4, len(out))
    return bytes(out)


def render(source, original, adaptive):
    size = Image.open(io.BytesIO(original)).width
    if not 32 <= size <= 512:
        raise ValueError("Unexpected icon dimensions")
    edge = round(size * 0.65) if adaptive else size
    logo = ImageOps.fit(source, (edge, edge), Image.Resampling.LANCZOS)
    canvas = Image.new('RGBA', (size, size), source.getpixel((0, 0)))
    canvas.paste(logo, ((size-edge)//2,)*2)
    info = PngImagePlugin.PngInfo()
    info.add_text("Software", "streaks-gphotos")
    out = io.BytesIO()
    canvas.save(out, "PNG", pnginfo=info)
    return out.getvalue()


def repack_apk(src, dest):
    logo = Image.open('.github/icons/icon.png').convert('RGBA')
    with zipfile.ZipFile(src) as apk, zipfile.ZipFile(dest, 'w') as result:
        targets = launcher_files(src, apk.namelist())
        for entry in apk.infolist():
            name = entry.filename
            if re.fullmatch(r'META-INF/(MANIFEST.MF|[^/]+\.(SF|RSA|DSA|EC))', name, re.I):
                continue
            data = apk.read(entry)
            if name == 'AndroidManifest.xml':
                data = restrict_manifest(data)
            if name in targets:
                data = render(logo, data, 'adaptiveproduct' in targets[name])
            entry.extra = b''
            if name == 'resources.arsc' or name.endswith('.so'):
                entry.compress_type = zipfile.ZIP_STORED
            result.writestr(entry, data)


if __name__ == '__main__':
    repack_apk(*sys.argv[1:])
