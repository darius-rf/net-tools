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

from lib.common import parse_headers, read_bytes, write_bytes, eprint


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def main():
    parser = argparse.ArgumentParser(description='Small curl-style HTTP helper.')
    parser.add_argument('url')
    parser.add_argument('-X', '--method', default='GET')
    parser.add_argument('-H', '--header', action='append', default=[])
    parser.add_argument('-d', '--data')
    parser.add_argument('--data-file')
    parser.add_argument('-i', '--include', action='store_true', help='Print response headers')
    parser.add_argument('-L', '--follow', action='store_true', default=True)
    parser.add_argument('--no-follow', dest='follow', action='store_false')
    parser.add_argument('-o', '--output')
    parser.add_argument('-t', '--timeout', type=float, default=20.0)
    parser.add_argument('--json', action='store_true', help='Send JSON with content-type header')
    parser.add_argument('--verbose', action='store_true')
    args = parser.parse_args()

    data = None
    headers = parse_headers(args.header)
    if args.data_file:
        data = read_bytes(args.data_file)
    elif args.data is not None:
        data = args.data.encode('utf-8')
    if args.json and data is not None and 'Content-Type' not in headers:
        headers['Content-Type'] = 'application/json'

    req = request.Request(args.url, data=data, headers=headers, method=args.method.upper())
    opener = request.build_opener()
    if not args.follow:
        opener = request.build_opener(NoRedirect())

    start = time.time()
    try:
        with opener.open(req, timeout=args.timeout) as resp:
            body = resp.read()
            elapsed = time.time() - start
            if args.include:
                http_version = '1.1' if getattr(resp, 'version', 11) == 11 else '1.0'
                print('HTTP/{} {} {}'.format(http_version, resp.status, resp.reason))
                for k, v in resp.headers.items():
                    print('{}: {}'.format(k, v))
                print()
            print('Status: {} {}'.format(resp.status, resp.reason))
            print('Time: {:.3f}s'.format(elapsed))
            if args.verbose:
                print('Final URL: {}'.format(resp.geturl()))
            if args.output:
                write_bytes(args.output, body)
            else:
                sys.stdout.buffer.write(body)
            return 0
    except error.HTTPError as exc:
        body = exc.read()
        print('Status: {} {}'.format(exc.code, exc.reason))
        if args.include:
            for k, v in exc.headers.items():
                print('{}: {}'.format(k, v))
            print()
        if args.output:
            write_bytes(args.output, body)
        else:
            sys.stdout.buffer.write(body)
        return 0
    except Exception as exc:
        eprint('Request failed: {}'.format(exc))
        return 1


if __name__ == '__main__':
    sys.exit(main())
