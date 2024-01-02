#!/usr/bin/env python3
from __future__ import print_function

import argparse
import sys
import uuid


def main():
    parser = argparse.ArgumentParser(description='Generate UUIDs and namespace UUIDs.')
    parser.add_argument('--v', '--version', dest='version', default='4', choices=['1', '3', '4', '5'])
    parser.add_argument('--namespace', choices=['dns', 'url', 'oid', 'x500'])
    parser.add_argument('--name')
    parser.add_argument('-n', '--count', type=int, default=1)
    args = parser.parse_args()

    ns_map = {'dns': uuid.NAMESPACE_DNS, 'url': uuid.NAMESPACE_URL, 'oid': uuid.NAMESPACE_OID, 'x500': uuid.NAMESPACE_X500}

    for _ in range(max(1, args.count)):
        if args.version == '1':
            print(uuid.uuid1())
        elif args.version == '4':
            print(uuid.uuid4())
        elif args.version in ('3', '5'):
            if not args.namespace or args.name is None:
                raise SystemExit('namespace and name are required for UUID v3/v5')
            ns = ns_map[args.namespace]
            fn = uuid.uuid3 if args.version == '3' else uuid.uuid5
            print(fn(ns, args.name))
    return 0


if __name__ == '__main__':
    sys.exit(main())
# init uuid tool
# improve randomness handling
// adjust logic
// improve behavior
// fix edge case
// refactor pass
// works locally
// refactor pass
