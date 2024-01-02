#!/usr/bin/env python3
from __future__ import print_function

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import argparse
import re
import sys

from lib.common import read_text


def main():
    parser = argparse.ArgumentParser(description='Filter and summarize log lines.')
    parser.add_argument('path', nargs='?', default='-')
    parser.add_argument('--contains')
    parser.add_argument('--regex')
    parser.add_argument('--ignore-case', action='store_true')
    parser.add_argument('--count', action='store_true', help='Only print the number of matching lines')
    args = parser.parse_args()

    text = read_text(args.path)
    flags = re.I if args.ignore_case else 0
    pattern = re.compile(args.regex, flags) if args.regex else None
    contains = args.contains.lower() if args.contains and args.ignore_case else args.contains

    matches = []
    for line in text.splitlines():
        ok = True
        if contains is not None:
            hay = line.lower() if args.ignore_case else line
            ok = contains in hay
        if ok and pattern is not None:
            ok = bool(pattern.search(line))
        if ok:
            matches.append(line)

    if args.count:
        print(len(matches))
    else:
        for line in matches:
            print(line)
    return 0


if __name__ == '__main__':
    sys.exit(main())
# init log parser
# add filter logic
// patch bug
// small tweak
// wip
// still broken but closer
// fix edge case
// cleanup
