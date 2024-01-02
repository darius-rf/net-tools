#!/usr/bin/env python3
from __future__ import print_function

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import argparse
import base64
import sys

from lib.common import read_bytes, eprint


def main():
    parser = argparse.ArgumentParser(description='Base64 encode and decode text or files.')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--encode', action='store_true')
    mode.add_argument('--decode', action='store_true')
    parser.add_argument('path', nargs='?', help='File path or - for stdin')
    parser.add_argument('--text', help='Use literal text instead of a file')
    parser.add_argument('-o', '--output', help='Write result to a file instead of stdout')
    args = parser.parse_args()

    try:
        source = args.text.encode('utf-8') if args.text is not None else read_bytes(args.path)
        if args.encode:
            out = base64.b64encode(source)
            if args.output:
                with open(args.output, 'wb') as fh:
                    fh.write(out)
            else:
                sys.stdout.write(out.decode('ascii'))
                if not out.endswith(b'\n'):
                    sys.stdout.write('\n')
        else:
            out = base64.b64decode(source)
            if args.output:
                with open(args.output, 'wb') as fh:
                    fh.write(out)
            else:
                try:
                    sys.stdout.write(out.decode('utf-8'))
                except Exception:
                    sys.stdout.buffer.write(out)
        return 0
    except Exception as exc:
        eprint('Base64 error: {}'.format(exc))
        return 1


if __name__ == '__main__':
    sys.exit(main())
# tweak 1
# init base64 tool
# add encoding logic
// small tweak
// debug session
// improve behavior
// adjust logic
// small tweak
// fix edge case @ 1777969616
// improve behavior
