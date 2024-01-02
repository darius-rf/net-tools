#!/usr/bin/env python3
from __future__ import print_function

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import argparse
import concurrent.futures as futures
import sys
import time
from urllib import error, request

from lib.common import human_duration


def check(url, timeout, method):
    req = request.Request(url, method=method)
    start = time.time()
    try:
        with request.urlopen(req, timeout=timeout) as resp:
            return url, resp.status, resp.reason, time.time() - start
    except error.HTTPError as exc:
        return url, exc.code, exc.reason, time.time() - start
    except Exception as exc:
        return url, None, str(exc), time.time() - start


def main():
    parser = argparse.ArgumentParser(description='Check many URLs and report status and timing.')
    parser.add_argument('urls', nargs='+')
    parser.add_argument('--timeout', type=float, default=10.0)
    parser.add_argument('--method', default='HEAD')
    parser.add_argument('--workers', type=int, default=8)
    args = parser.parse_args()

    bad = 0
    with futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        for url, status, reason, elapsed in pool.map(lambda u: check(u, args.timeout, args.method), args.urls):
            if status is None or status >= 400:
                bad += 1
            status_text = str(status) if status is not None else 'ERR'
            print('{:<50} {:>4} {:<20} {}'.format(url, status_text, reason, human_duration(elapsed)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
# init status check
# retry support
// small tweak
// temporary fix
// fix edge case
// refactor pass
// improve behavior
// cleanup
// refactor pass
// works locally
// small tweak
// still broken but closer
// temporary fix
// wip
