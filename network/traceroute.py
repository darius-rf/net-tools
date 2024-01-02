#!/usr/bin/env python3
from __future__ import print_function

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import argparse
import os
import subprocess
import sys

from lib.common import which, eprint


def main():
    parser = argparse.ArgumentParser(description='Traceroute wrapper with best available native command.')
    parser.add_argument('target', help='Target host or IP')
    parser.add_argument('--max-hops', type=int, default=30)
    parser.add_argument('--timeout', type=float, default=3.0)
    args = parser.parse_args()

    if os.name == 'nt' and which('tracert'):
        cmd = ['tracert', '-h', str(args.max_hops), '-w', str(int(args.timeout * 1000)), args.target]
    elif which('traceroute'):
        cmd = ['traceroute', '-m', str(args.max_hops), '-w', str(args.timeout), args.target]
    elif which('tracepath'):
        cmd = ['tracepath', args.target]
    else:
        eprint('No traceroute/tracert/tracepath command found on this system.')
        eprint('Install a native traceroute utility for the most accurate hop-by-hop path output.')
        return 1

    proc = subprocess.run(cmd)
    return proc.returncode


if __name__ == '__main__':
    sys.exit(main())
