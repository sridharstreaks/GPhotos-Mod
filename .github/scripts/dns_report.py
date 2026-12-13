"""Summarize DNS questions from an isolated, account-free Android emulator."""
import os
import re
import sys

KNOWN = ('google.com', 'googleapis.com', 'googleusercontent.com', 'gstatic.com',
         'gvt1.com', 'gvt2.com', 'android.com', 'googlevideo.com', 'googlezip.net')


def report(lines):
    domains = set()
    for line in lines:
        match = re.search(r'\b(?:A|AAAA|HTTPS)\? ([a-z0-9.-]{1,253})\.', line.lower(), re.I)
        if match:
            domains.add(match[1].strip('.'))
    unknown = sorted(d for d in domains if not any(d == root or d.endswith('.'+root) for root in KNOWN))
    return sorted(domains), unknown


if __name__ == '__main__':
    hosts, other = report(sys.stdin)
    if other:
        print('::warning::Review DNS names outside the emulator baseline: ' + ', '.join(other[:30]))
    if not hosts:
        print('::warning::No readable DNS questions. Network visibility is incomplete.')
    with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as summary:
        print('### Emulator DNS during launch', file=summary)
        print('Includes OS and GmsCore traffic. Cached names, IP-only and encrypted DNS may be absent.', file=summary)
        print('Observed', len(hosts), 'names. Outside expected suffixes', len(other), file=summary)
        for host in hosts[:100]:
            print('-', host, '(review)' if host in other else '', file=summary)
