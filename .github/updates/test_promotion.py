import os
import unittest
from unittest.mock import patch
from promotion import plan, proof, receipts, source, ROOT
from qualify import next_tag
from provider import PROVIDERS, options, check_applied

PHOTOS = '8.4.0.1038368332'
CANDIDATE = dict(provider='kazexor', version='1.145.0', digest='a'*64)
OLD = dict(tag_name='v'+PHOTOS+'-r2', body='https://github.com/k4z3x0r/kazexor-patches v1.136.0.')


class Promotion(unittest.TestCase):
    def test_digest_version_and_photos_are_bound(self):
        approvals = {proof(CANDIDATE,PHOTOS)}
        self.assertEqual(plan([CANDIDATE],PHOTOS,approvals)[0], CANDIDATE)
        for candidate,photos in [(dict(CANDIDATE,digest='b'*64),PHOTOS),
                                 (dict(CANDIDATE,version='1.146.0'),PHOTOS),
                                 (dict(CANDIDATE,version='2.0.0'),PHOTOS),
                                 (CANDIDATE,'8.5.0.123')]:
            self.assertEqual(plan([candidate],photos,approvals)[0],{'provider':'kazexor'})

    @patch.dict(os.environ, GITHUB_SHA='base')
    @patch('promotion.api')
    def test_jobs(self, api):
        run = dict(head_sha='base',head_branch='main',event='schedule',
                   head_repository=dict(full_name=ROOT),conclusion='success',id=5)
        api.side_effect = [dict(workflow_runs=[dict(run, head_branch='other'),
                            dict(run, head_sha='old'),dict(run, event='pull_request'),run]),
                           dict(jobs=[dict(name='passed',conclusion='success'),
                                      dict(name='blocked',conclusion='skipped')])]
        self.assertEqual(receipts(),{'passed'})
        self.assertEqual(api.call_count, 2)

    @patch('promotion.api')
    def test_reject_tool_changes(self, api):
        diff = dict(status='ahead', merge_base_commit=dict(sha=PROVIDERS['kazexor']['commit']))
        for path in ['gradlew','.github/workflows/release.yml','extensions/bin.jar','gradle.properties']:
            api.side_effect = [dict(sha='a'*40),dict(diff,files=[dict(filename=path)])]
            with self.assertRaises(ValueError):
                source(CANDIDATE)
        api.side_effect = [dict(sha='a'*40),dict(diff,files=[dict(filename='patches/src/Example.kt')])]
        self.assertEqual(source(CANDIDATE)[1], 'a'*40)

    def test_patch_revision_and_no_repeat(self):
        self.assertEqual(next_tag(PHOTOS,'kazexor','1.145.0',OLD),'v'+PHOTOS+'-r3')
        self.assertIsNone(next_tag(PHOTOS,'kazexor','1.136.0',OLD))
        self.assertIsNone(next_tag(PHOTOS,'devanced','1.6.6',OLD))
        self.assertIsNotNone(next_tag(PHOTOS,'kazexor','1.136.0',OLD,True))
        with self.assertRaises(ValueError):
            next_tag(PHOTOS,'kazexor','1.136.0',dict(OLD,body=OLD['body'].replace('136','145')))
        with self.assertRaises(ValueError):
            next_tag('8.3.0.1','kazexor','1.136.0',OLD,True)

    def test_opt_in_only(self):
        with patch.dict(os.environ, EXTRAS='false'):
            base = options('kazexor')
        with patch.dict(os.environ, EXTRAS='true'):
            self.assertEqual(len(options('kazexor')),len(base)+6)
            with self.assertRaises(ValueError):
                options('devanced')
            with self.assertRaises(ValueError):
                check_applied('kazexor','\n'.join('INFO: Applied: '+v for v in base))
