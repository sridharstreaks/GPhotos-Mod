import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
import tempfile
import json

from compare import differences, timestamp_only
import recovery


class SecurityChecks(unittest.TestCase):
    def test_timestamp_only(self):
        a = b'Timestamp: 1234567890123\r\nName: a'
        b = b'Timestamp: 9234567890123\r\nName: a'
        self.assertTrue(timestamp_only(a,b))
        self.assertFalse(timestamp_only(a,b+b'x'))
        self.assertFalse(timestamp_only(a+a,b+b))

    def test_compare(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp)/'a', Path(tmp)/'b'
            for file in (a,b):
                with ZipFile(file,'w') as z:
                    z.writestr('classes.dex', b'example')
            self.assertEqual(differences(a,b), [])
            with ZipFile(b,'a') as z:
                z.writestr('added', b'new')
            self.assertEqual(differences(a,b), ['added'])

    def setUp(self):
        self.pin = json.loads(Path('.github/security/recovery.json').read_text())
        self.old = dict(id=self.pin['id'], draft=False, prerelease=False,
                        tag_name='v8.3.0.1032258758', assets=[
                            dict(name=k,digest=v) for k,v in self.pin['assets'].items()])

    def test_restore(self):
        with patch('recovery.api',side_effect=[self.old,{},self.old]) as api:
            recovery.restore(self.pin)
            self.assertEqual(api.call_count,3)
            self.assertIn('make_latest=true',api.call_args_list[1].args)

    def test_reject_changed_assets(self):
        self.old['assets'][0]['digest'] = 'changed'
        with patch('recovery.api',return_value=self.old) as api, self.assertRaises(ValueError):
            recovery.restore(self.pin)
        api.assert_called_once()

    def test_rollback_after_failed_promotion(self):
        new = dict(id=4, assets=[dict(name='apk',digest='ok')])
        corrupt = dict(id=4, assets=[])
        with patch('recovery.snapshot',return_value=self.pin), patch('subprocess.run'), \
             patch('recovery.expected',return_value={'apk':'ok'}), \
             patch('recovery.api',side_effect=[new,self.old,{},corrupt,corrupt]), \
             patch.dict('os.environ',GITHUB_SHA='fake'), patch('recovery.restore') as restore, \
             self.assertRaises(ValueError):
            recovery.publish('v9.0.0.0')
        restore.assert_called_once_with(self.pin)
