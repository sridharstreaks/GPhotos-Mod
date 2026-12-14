import unittest
from unittest.mock import patch
import check


class Versions(unittest.TestCase):
    def test_pins(self):
        self.assertEqual(len(check.pins()), 3)
        for value in check.pins().values():
            self.assertEqual(check.compare(value, value), 'Current')

    def test_numeric_order(self):
        self.assertEqual(check.compare('8.9.0.999', '8.10.0.1000'), 'Review')
        self.assertEqual(check.compare('1.2.1', '1.2.2'), 'Review')

    def test_untrusted_or_stale(self):
        for version in ('1.0.0', '2.0.0-beta', '2.0.0\n::error::', '2.0.0.0'):
            with self.assertRaises(ValueError):
                check.compare('1.2.1', version)

    @patch.dict('os.environ', {}, clear=True)
    @patch('builtins.print')
    @patch('check.release', return_value='99.0.0')
    @patch('check.photos', side_effect=TimeoutError)
    @patch('check.time.sleep')
    def test_partial_report(self, sleep, photos, release, output):
        self.assertEqual(check.main(), 1)
        self.assertEqual(release.call_count, 2)
        self.assertEqual(photos.call_count, 3)
        report = output.call_args.args[0]
        self.assertIn('Check failed', report)
        self.assertIn('Review', report)

    @patch.dict('os.environ', {}, clear=True)
    @patch('builtins.print')
    @patch('check.release', return_value='99.0.0')
    @patch('check.photos')
    def test_also_check_current_for_patch_updates(self, photos, release, output):
        import os
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder:
            path = check.Path(folder) / 'output'
            os.environ['GITHUB_OUTPUT'] = str(path)
            photos.return_value = check.pins()['Google Photos']
            self.assertEqual(check.main(), 0)
            self.assertEqual(path.read_text(), 'candidate=' + photos.return_value + '\n')
            path.unlink()
            photos.return_value = '99.0.0.123'
            self.assertEqual(check.main(), 0)
            self.assertEqual(path.read_text(), 'candidate=99.0.0.123\n')

    def test_candidate_boundaries(self):
        trial = (check.ROOT / 'workflows/updates.yml').read_text()
        production = (check.ROOT / 'workflows/build_and_patch.yml').read_text()
        self.assertIn('morphe-desktop/releases/download/', trial)
        self.assertNotIn('source-check.yml\n  build:', production)
        self.assertNotIn('direct_apk_url', production)
        self.assertNotIn('8.3.0.', production)
        for forbidden in ('secrets.', 'sign-release.sh', ': write', 'apk-signing', 'recovery.py'):
            self.assertNotIn(forbidden, trial)
        self.assertIn('api: [35, 36, 37]', (check.ROOT / 'workflows/provider-device.yml').read_text())
