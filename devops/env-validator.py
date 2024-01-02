#!/usr/bin/env python3
from __future__ import print_function

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import argparse
import os
import re
import sys

from lib.common import load_env_file, eprint


def main():
    parser = argparse.ArgumentParser(description='Validate environment variables from the current process or a .env file.')
    parser.add_argument('--env-file')
    parser.add_argument('--require', action='append', default=[], help='Required variable name or NAME=regex')
    parser.add_argument('--allow-empty', action='store_true')
    args = parser.parse_args()

    env = dict(os.environ)
    if args.env_file:
        env.update(load_env_file(args.env_file))

    bad = 0
    for item in args.require:
        if '=' in item:
            name, pattern = item.split('=', 1)
            value = env.get(name)
            if value is None or (not args.allow_empty and value == ''):
                print('MISSING   {}'.format(name))
                bad += 1
            elif not re.fullmatch(pattern, value):
                print('INVALID   {}={}'.format(name, value))
                bad += 1
            else:
                print('OK        {}'.format(name))
        else:
            if item not in env or (not args.allow_empty and env.get(item, '') == ''):
                print('MISSING   {}'.format(item))
                bad += 1
            else:
                print('OK        {}'.format(item))

    if bad:
        eprint('{} validation issue(s) found'.format(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
