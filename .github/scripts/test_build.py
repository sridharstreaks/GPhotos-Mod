import io
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from download_apk import _validate_direct_url, select
from repack_apk import repack_apk
from verify import GOOGLE_CERT, GOOGLE_ROTATED, MOD, STOCK, identity, signer, verify


class BuildTests(unittest.TestCase):
    def test_release_lookup(self):
        for status in (200, 404, 403, 401, 500, 429, 0):
            proc = subprocess.run(['bash', '.github/scripts/release.sh', str(status)],
                                  text=True, capture_output=True)
            self.assertEqual(proc.returncode == 0, status in (200, 404))
            self.assertEqual('publish=true' in proc.stdout, status == 404)

    def test_url(self):
        _validate_direct_url('https://www.apkmirror.com/download.php?key=test')
        for host in ('apkmirror.com.evil', 'evilapkmirror.com', 'apkmirror.com@evil',
                     'test@apkmirror.com', 'apkmirror.com:8888', 'evil\\@apkmirror.com'):
            with self.assertRaises(ValueError):
                _validate_direct_url('https://' + host + '/')

    def test_catalog(self):
        links = ['https://www.apkmirror.com/apk/google-inc/photos/google-photos-' + v +
                 '-release/google-photos-' + v + '-2-android-apk-download/' for v in
                 ('8-3-0-1032258758', '8-10-0-123')]
        self.assertEqual(select(links, '8.3.0.1032258758'), links[0])
        self.assertEqual(select(links, ''), links[1])
        self.assertIsNone(select(links, '7.0.0.123'))

    def test_cert(self):
        report = 'Signer #1 certificate SHA-256 digest: ' + GOOGLE_CERT + '\n'
        self.assertEqual(signer(report), GOOGLE_CERT)
        with self.assertRaises(ValueError):
            signer(report + report.replace(GOOGLE_CERT, '0' * 64))

    def test_android37_rotation(self):
        report = (f'V3.1 Signer: (minSdkVersion=33, maxSdkVersion=2147483647) certificate SHA-256 digest: {GOOGLE_ROTATED}\n'
                  f'V3.0 Signer: (minSdkVersion=24, maxSdkVersion=32) certificate SHA-256 digest: {GOOGLE_CERT}\n'
                  f'Source Stamp Signer: certificate SHA-256 digest: {"1" * 64}\n')
        self.assertIn(GOOGLE_ROTATED, signer(report, stock=True))
        with self.assertRaises(ValueError):
            signer(report.replace(GOOGLE_ROTATED, '0' * 64), stock=True)

    def test_identity(self):
        line = f"package: name='{STOCK}' versionCode='1' versionName='8.3.0.123'"
        self.assertEqual(identity(line, True), '8.3.0.123')
        for bad in (line, line.replace(STOCK, MOD)):
            with self.assertRaises(ValueError):
                identity(bad, False)

    def test_repack(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp)/'src.apk', Path(tmp)/'dst.apk'
            buf = io.BytesIO()
            Image.new('RGB', (48, 48), 'red').save(buf, 'PNG')
            with zipfile.ZipFile(src, 'w', zipfile.ZIP_DEFLATED) as apk:
                for name in ['resources.arsc', 'classes.dex', 'AndroidManifest.xml', 'META-INF/OLD.SF']:
                    apk.writestr(name, b'data')
                for density in range(5):
                    for icon in ['adaptiveproduct_photos_2025_foreground_color_108',
                                 'product_logo_photos_2025_launcher_color_48',
                                 'product_logo_photos_2025_round_launcher_color_48']:
                        apk.writestr(f'res/mipmap-{density}/{icon}.png', buf.getvalue())
            with patch('repack_apk.restrict_manifest', side_effect=lambda data: data):
                repack_apk(src, dst)
            with zipfile.ZipFile(dst) as apk:
                self.assertNotIn('META-INF/OLD.SF', apk.namelist())
            info = f"package: name='{MOD}' versionCode='1' versionName='8.3.0.123'\napplication-label:'streaks-gphotos'"
            info += "\nuses-permission: name='android.permission.INTERNET'"
            with patch.dict('os.environ', TOOLS=tmp), patch('subprocess.check_output', return_value=info):
                self.assertEqual(verify(dst, 'unsigned'), '8.3.0.123')


class BoundaryTests(unittest.TestCase):
    def test_security_flags_and_exports(self):
        from audit import compare, ET, ANDROID
        base = ET.fromstring('<manifest><uses-sdk/><application/></manifest>')
        for key in ('debuggable', 'testOnly', 'usesCleartextTraffic'):
            candidate = ET.fromstring(ET.tostring(base))
            candidate.find('application').set(ANDROID + key, 'true')
            with self.assertRaises(ValueError):
                compare(base, candidate)
        candidate = ET.fromstring(ET.tostring(base))
        service = ET.SubElement(candidate.find('application'), 'service', {ANDROID + 'name': 'test'})
        service.set(ANDROID + 'exported', 'false')
        compare(base, candidate)
        service.set(ANDROID + 'exported', 'true')
        with self.assertRaises(ValueError):
            compare(base, candidate)


class NetworkSummaryTests(unittest.TestCase):
    def test_domain_boundary(self):
        from dns_report import report
        names, review = report(['A? photos.google.com. (22)', 'AAAA? fakegoogle.com. (21)',
                                'A? google.com.bad.example. (30)', 'HTTPS? photos.google.com. (22)'])
        self.assertEqual(len(names), 3)
        self.assertEqual(review, ['fakegoogle.com', 'google.com.bad.example'])

    def test_emulator_ip_filter(self):
        from dns_report import destinations, report
        addresses = set()
        lines = ['IP 10.0.2.15.1111 > 10.0.2.3.53: 10+ A? photos.google.com. (32)',
                 'IP 10.0.2.15.1111 > 8.8.8.8.443: UDP',
                 'IP 8.8.8.8.443 > 10.0.2.15.1111: UDP']
        self.assertEqual(report(destinations(lines, addresses)), (['photos.google.com'], []))
        self.assertEqual(addresses, {'8.8.8.8'})
