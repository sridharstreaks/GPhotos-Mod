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
    def test_partial_report(self, photos, release, output):
        self.assertEqual(check.main(), 1)
        self.assertEqual(release.call_count, 2)
        report = output.call_args.args[0]
        self.assertIn('Check failed', report)
        self.assertIn('Review', report)
