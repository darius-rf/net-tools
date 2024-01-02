#!/usr/bin/env python3
from __future__ import print_function

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import argparse
import base64
import json
import sys

from lib.common import eprint


def b64url_decode(part):
    padding = '=' * (-len(part) % 4)
    return base64.urlsafe_b64decode(part + padding)


def decode_jwt(token):
    parts = token.strip().split('.')
    if len(parts) < 2:
        raise ValueError('JWT must contain at least header.payload')
    header = json.loads(b64url_decode(parts[0]).decode('utf-8', errors='replace'))
    payload = json.loads(b64url_decode(parts[1]).decode('utf-8', errors='replace'))
    signature = parts[2] if len(parts) > 2 else ''
    return header, payload, signature


def main():
    parser = argparse.ArgumentParser(description='Decode JWT header and payload without verification.')
    parser.add_argument('token')
    args = parser.parse_args()
    try:
        header, payload, signature = decode_jwt(args.token)
        print('Header:')
        print(json.dumps(header, indent=2, sort_keys=True))
        print()
        print('Payload:')
        print(json.dumps(payload, indent=2, sort_keys=True))
        if signature:
            print()
            print('Signature: {}'.format(signature))
        return 0
    except Exception as exc:
        eprint('Decode failed: {}'.format(exc))
        return 1


if __name__ == '__main__':
    sys.exit(main())
