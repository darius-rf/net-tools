#!/usr/bin/env python3
from __future__ import print_function

import argparse
import secrets
import string
import sys


def main():
    parser = argparse.ArgumentParser(description='Generate random passwords.')
    parser.add_argument('-l', '--length', type=int, default=24)
    parser.add_argument('--no-symbols', action='store_true')
    parser.add_argument('--no-digits', action='store_true')
    parser.add_argument('--easy-read', action='store_true', help='Avoid ambiguous characters')
    args = parser.parse_args()

    chars = string.ascii_letters
    if not args.no_digits:
        chars += string.digits
    if not args.no_symbols:
        chars += '!@#$%^&*()-_=+[]{};:,.?/'
    if args.easy_read:
        for ch in ('O', '0', 'I', 'l', '1', '|', '`', "'", '"', ':', ';'):
            chars = chars.replace(ch, '')

    print(''.join(secrets.choice(chars) for _ in range(max(1, args.length))))
    return 0


if __name__ == '__main__':
    sys.exit(main())
