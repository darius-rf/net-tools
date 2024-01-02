#!/usr/bin/env python3
from __future__ import print_function

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import argparse
import sys
from urllib import error, request

from lib.common import eprint


def main():
    parser = argparse.ArgumentParser(description='Inspect response headers for a URL.')
    parser.add_argument('url')
    parser.add_argument('--method', default='HEAD')
    parser.add_argument('--timeout', type=float, default=20.0)
    args = parser.parse_args()

    req = request.Request(args.url, method=args.method.upper())
    try:
        with request.urlopen(req, timeout=args.timeout) as resp:
            print('Status: {} {}'.format(resp.status, resp.reason))
            for k, v in resp.headers.items():
                print('{}: {}'.format(k, v))
            return 0
    except error.HTTPError as exc:
        print('Status: {} {}'.format(exc.code, exc.reason))
        for k, v in exc.headers.items():
            print('{}: {}'.format(k, v))
        return 0
    except Exception as exc:
        eprint('Request failed: {}'.format(exc))
        return 1


if __name__ == '__main__':
    sys.exit(main())
