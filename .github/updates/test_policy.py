from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import check
import provider
import qualify
import watch


class Policy(unittest.TestCase):
    def test_lag_counts_minor_versions(self):
        urls = [f'/google-photos-{v}-0-123-android-apk-download/' for v in ['8-3','8-4','8-4','8-5','8-10']]
        urls.append('/google-photos-9-0-0-123-bundle-android-apk-download/')
        self.assertEqual(check.lag(urls, '8.3.0.1032258758'), 3)

    def test_order(self):
        self.assertEqual(list(provider.PROVIDERS), ['kazexor','kasimeka','devanced'])
        for name, record in provider.PROVIDERS.items():
            self.assertRegex(record['sha256'], '^[a-f0-9]{64}$')
            self.assertTrue(any('GmsCore' in opt for opt in provider.OPTIONS[name]))
            self.assertNotIn('-f', provider.OPTIONS[name])

    def test_tag(self):
        self.assertEqual(qualify.from_tag('v8.4.0.113-r2'), '8.4.0.113')
        for bad in ['v8.4.0.113-r2\n','v8.1.0','latest','--help','v8.1.1.2-beta']:
            with self.assertRaises(ValueError):
                qualify.from_tag(bad)
        self.assertGreater(watch.version('8.10.0.1'), watch.version('8.9.0.888'))

    def test_gms_reference(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'test.apk'
            with ZipFile(path,'w') as z:
                z.writestr('classes.dex',b'com.google.android.gms')
            with self.assertRaises(ValueError):
                provider.check_gms(path)
            with ZipFile(path,'a') as z:
                z.writestr('classes2.dex',b'app.revanced.android.gms')
            provider.check_gms(path)

    @patch('provider.subprocess.run')
    @patch('provider.Path.read_bytes',return_value=b'untrusted')
    def test_changed_bundle(self, read, run):
        with self.assertRaises(ValueError):
            provider.fetch('kazexor')
        run.assert_called_once()

    def test_reject_partial_patch(self):
        log = 'INFO: Applied: GmsCore support'
        for text in ['INFO: Applying 0 patches...', log]:
            with self.assertRaises(ValueError):
                provider.check_applied('devanced', text)
        provider.check_applied('devanced', log + '\nINFO: Applied: Spoof features')

    @patch('check.release')
    def test_fallback(self, release):
        release.return_value = '8.3.0.1032258758-r2'
        self.assertEqual(check.fallback(), '8.4.0.1038368332')
        release.return_value = '8.10.0.111-r2'
        self.assertEqual(check.fallback(), '8.10.0.111')
        release.return_value = 'latest'
        with self.assertRaises(ValueError):
            check.fallback()
