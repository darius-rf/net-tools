#!/usr/bin/env python3
from __future__ import print_function

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import argparse
import socket
import subprocess
import sys

from lib.common import which, eprint


def lookup_basic(name):
    rows = []
    try:
        infos = socket.getaddrinfo(name, None)
        seen = set()
        for info in infos:
            ip = info[4][0]
            if ip not in seen:
                seen.add(ip)
                rows.append(('A/AAAA', ip))
    except socket.gaierror as exc:
        rows.append(('error', str(exc)))
    return rows


def lookup_via_nslookup(name):
    if not which('nslookup'):
        return []
    proc = subprocess.run(['nslookup', name], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
    return [('nslookup', proc.stdout.strip())]


def reverse_lookup(addr):
    try:
        host, aliases, ips = socket.gethostbyaddr(addr)
        return [('PTR', host)] + [('alias', a) for a in aliases] + [('ip', i) for i in ips]
    except socket.herror as exc:
        return [('error', str(exc))]


def main():
    parser = argparse.ArgumentParser(description='DNS lookup tool using standard library primitives.')
    parser.add_argument('target', help='Domain name or IP address')
    parser.add_argument('--reverse', action='store_true', help='Force PTR lookup')
    parser.add_argument('--nslookup', action='store_true', help='Include system nslookup output when available')
    args = parser.parse_args()

    rows = []
    if args.reverse:
        rows.extend(reverse_lookup(args.target))
    else:
        rows.extend(lookup_basic(args.target))
        try:
            host, aliases, ips = socket.gethostbyname_ex(args.target)
            rows.append(('canonical', host))
            for alias in aliases:
                rows.append(('alias', alias))
            for ip in ips:
                rows.append(('address', ip))
        except socket.gaierror:
            pass

    if args.nslookup:
        rows.extend(lookup_via_nslookup(args.target))

    for key, value in rows:
        print('{:<10} {}'.format(key, value))
    return 0


if __name__ == '__main__':
    sys.exit(main())
