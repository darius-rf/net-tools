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

from lib.common import read_text, eprint


def extract(obj, path):
    cur = obj
    for part in path.split('.'):
        if part == '':
            continue
        if part.endswith(']') and '[' in part:
            key, idx = part[:-1].split('[', 1)
            if key:
                cur = cur[key]
            cur = cur[int(idx)]
        else:
            cur = cur[part]
    return cur


def main():
    parser = argparse.ArgumentParser(description='Pretty print and inspect JSON.')
    parser.add_argument('path', nargs='?', default='-')
    parser.add_argument('--indent', type=int, default=2)
    parser.add_argument('--sort-keys', action='store_true', default=True)
    parser.add_argument('--compact', action='store_true')
    parser.add_argument('--get', help='Extract dotted path, e.g. a.b[0].c')
    args = parser.parse_args()

    try:
        obj = json.loads(read_text(args.path))
        if args.get:
            obj = extract(obj, args.get)
        if args.compact:
            print(json.dumps(obj, ensure_ascii=False, sort_keys=args.sort_keys, separators=(',', ':')))
        else:
            print(json.dumps(obj, ensure_ascii=False, indent=args.indent, sort_keys=args.sort_keys))
        return 0
    except Exception as exc:
        eprint('JSON error: {}'.format(exc))
        return 1


if __name__ == '__main__':
    sys.exit(main())
