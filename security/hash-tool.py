#!/usr/bin/env python3
from __future__ import print_function

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import argparse
import hashlib
import sys

from lib.common import read_bytes, human_size, eprint


def compute(data, algs):
    out = {}
    for alg in algs:
        h = hashlib.new(alg)
        h.update(data)
        out[alg] = h.hexdigest()
    return out


def main():
    parser = argparse.ArgumentParser(description='Hash text or files with common digests.')
    parser.add_argument('path', nargs='?', help='File path, or omit with --text')
    parser.add_argument('--text', help='Hash literal text instead of a file')
    parser.add_argument('--alg', action='append', default=['sha256'], help='Digest algorithm (repeatable)')
    args = parser.parse_args()

    algs = []
    for alg in args.alg:
        if alg not in algs:
            algs.append(alg)

    try:
        data = args.text.encode('utf-8') if args.text is not None else read_bytes(args.path)
    except Exception as exc:
        eprint('Read failed: {}'.format(exc))
        return 1

    for alg, digest in compute(data, algs).items():
        print('{:<10} {}'.format(alg, digest))
    if args.path:
        print('size       {}'.format(human_size(len(data))))
    return 0


if __name__ == '__main__':
    sys.exit(main())
# init hash tool
# add salt support
// patch bug
// temporary fix
// small tweak
// debug session
// wip
// temporary fix
// still broken but closer
// cleanup
// fix edge case
// temporary fix
// refactor pass
// adjust logic
