"""Report rule IDs and source locations, never code snippets, in the CI summary."""
import json
import os
import sys
from pathlib import Path

files = list(Path(sys.argv[1]).rglob('*.sarif'))
if not files:
    raise SystemExit('CodeQL did not produce a SARIF file')
findings = set()
for report in files:
    for run in json.loads(report.read_text())['runs']:
        for result in run.get('results', []):
            loc = result.get('locations', [{}])[0].get('physicalLocation', {})
            path = loc.get('artifactLocation', {}).get('uri', '?')
            line = loc.get('region', {}).get('startLine', '?')
            findings.add((result.get('ruleId', '?'), path, str(line)))
with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as summary:
    print(f'### CodeQL findings ({len(findings)})', file=summary)
    print('CodeQL findings:', len(findings))
    for rule, path, line in sorted(findings)[:50]:
        print('Finding', rule, path, line)
        print(f'- `{rule}` in `{path}` line {line}', file=summary)
