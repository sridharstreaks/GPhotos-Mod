"""Summarize DNS questions from an isolated, account-free Android emulator."""
import ipaddress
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


def destinations(lines, addresses):
    for line in lines:
        match = re.search(r' > ([0-9a-fA-F:.]+)\.\d+: ', line)
        if match:
            try:
                address = ipaddress.ip_address(match[1])
                if address.is_global and not address.is_multicast:
                    addresses.add(str(address))
            except ValueError:
                pass
        if '.53: ' in line:
            yield line


if __name__ == '__main__':
    addresses = set()
    hosts, other = report(destinations(sys.stdin, addresses))
    print('Emulator public IP count:', len(addresses), 'DNS names:', len(hosts))
    print('Public destinations:', ', '.join(sorted(addresses)[:80]))
    if other:
        print('::warning::Review DNS names outside the emulator baseline: ' + ', '.join(other[:30]))
    if not hosts:
        print('::warning::No readable DNS questions. Network visibility is incomplete.')
    with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as summary:
        print('### Emulator destinations during launch', file=summary)
        print('Includes OS and GmsCore traffic. Cached names, IP-only and encrypted DNS may be absent.', file=summary)
        print('Observed', len(hosts), 'names. Outside expected suffixes', len(other), file=summary)
        print('Public IP addresses:', ', '.join(sorted(addresses)[:80]) or 'None observed', file=summary)
        for host in hosts[:100]:
            print('-', host, '(review)' if host in other else '', file=summary)
