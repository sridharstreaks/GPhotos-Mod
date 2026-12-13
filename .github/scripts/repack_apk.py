"""Replace the actual Photos launcher resources before aligning and signing."""
import io
import re
import sys
import zipfile

from verify import launcher_files
from PIL import Image, ImageOps, PngImagePlugin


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
            if name in targets:
                data = render(logo, data, 'adaptiveproduct' in targets[name])
            entry.extra = b''
            if name == 'resources.arsc' or name.endswith('.so'):
                entry.compress_type = zipfile.ZIP_STORED
            result.writestr(entry, data)


if __name__ == '__main__':
    repack_apk(*sys.argv[1:])
