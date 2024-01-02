#!/usr/bin/env python3
from __future__ import print_function

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import argparse
import json
import sys
import time
from urllib import error, request

from lib.common import parse_headers, read_text, eprint


def main():
    parser = argparse.ArgumentParser(description='Webhook sender with timing and response inspection.')
    parser.add_argument('url')
    parser.add_argument('-X', '--method', default='POST')
    parser.add_argument('-H', '--header', action='append', default=[])
    parser.add_argument('-d', '--data')
    parser.add_argument('--data-file')
    parser.add_argument('--json-body', action='store_true', help='Treat body as JSON and auto-set content-type')
    parser.add_argument('--repeat', type=int, default=1)
    parser.add_argument('--timeout', type=float, default=20.0)
    parser.add_argument('--show-body', action='store_true')
    args = parser.parse_args()

    headers = parse_headers(args.header)
    body_text = None
    if args.data_file:
        body_text = read_text(args.data_file)
    elif args.data is not None:
        body_text = args.data

    if args.json_body and body_text is not None:
        headers.setdefault('Content-Type', 'application/json')

    for attempt in range(1, max(1, args.repeat) + 1):
        payload = None if body_text is None else body_text.encode('utf-8')
        req = request.Request(args.url, data=payload, headers=headers, method=args.method.upper())
        start = time.time()
        try:
            with request.urlopen(req, timeout=args.timeout) as resp:
                raw = resp.read()
                elapsed = time.time() - start
                print('Attempt {}: {} {} in {:.3f}s'.format(attempt, resp.status, resp.reason, elapsed))
                for k, v in resp.headers.items():
                    print('  {}: {}'.format(k, v))
                if args.show_body and raw:
                    print()
                    sys.stdout.buffer.write(raw)
                    if not raw.endswith(b'\n'):
                        print()
        except error.HTTPError as exc:
            raw = exc.read()
            elapsed = time.time() - start
            print('Attempt {}: {} {} in {:.3f}s'.format(attempt, exc.code, exc.reason, elapsed))
            for k, v in exc.headers.items():
                print('  {}: {}'.format(k, v))
            if args.show_body and raw:
                print()
                sys.stdout.buffer.write(raw)
                if not raw.endswith(b'\n'):
                    print()
        except Exception as exc:
            eprint('Attempt {} failed: {}'.format(attempt, exc))
            return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
