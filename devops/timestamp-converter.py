#!/usr/bin/env python3
from __future__ import print_function

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import argparse
import sys

from lib.common import parse_timestamp, format_timestamp, utc_now


def main():
    parser = argparse.ArgumentParser(description='Convert epoch and ISO timestamps.')
    parser.add_argument('value', nargs='?', help='Epoch seconds, ISO-8601, or omit for now')
    parser.add_argument('--local', action='store_true', help='Format local time instead of UTC')
    parser.add_argument('--epoch', action='store_true', help='Print epoch seconds only')
    args = parser.parse_args()

    dt = utc_now() if args.value is None else parse_timestamp(args.value)
    if args.epoch:
        print('{:.0f}'.format(dt.timestamp()))
    else:
        print(format_timestamp(dt, local=args.local))
    return 0


if __name__ == '__main__':
    sys.exit(main())
