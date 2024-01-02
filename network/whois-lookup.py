#!/usr/bin/env python3
from __future__ import print_function

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import argparse
import socket
import sys

from lib.common import eprint


def whois_query(server, query):
    with socket.create_connection((server, 43), timeout=10) as sock:
        sock.sendall((query + '\r\n').encode('utf-8'))
        chunks = []
        while True:
            data = sock.recv(4096)
            if not data:
                break
            chunks.append(data)
    return b''.join(chunks).decode('utf-8', errors='replace')


def referral_server_from_iana(query):
    try:
        tld = query.strip().split('.')[-1].lower()
        if not tld:
            return None
        text = whois_query('whois.iana.org', tld)
        for line in text.splitlines():
            if line.lower().startswith('refer:'):
                return line.split(':', 1)[1].strip()
    except Exception:
        return None
    return None


def main():
    parser = argparse.ArgumentParser(description='WHOIS lookup client.')
    parser.add_argument('query', help='Domain or IP to query')
    parser.add_argument('--server', help='Override WHOIS server')
    args = parser.parse_args()

    server = args.server or referral_server_from_iana(args.query) or 'whois.iana.org'
    try:
        print(whois_query(server, args.query))
        return 0
    except Exception as exc:
        eprint('WHOIS lookup failed: {}'.format(exc))
        return 1


if __name__ == '__main__':
    sys.exit(main())
