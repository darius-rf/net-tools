#!/usr/bin/env python3
from __future__ import print_function

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import argparse
import json
import os
import sys

from lib.common import iter_files, read_bytes, sha_digest, eprint


MANIFEST_VERSION = 1


def create_manifest(paths, alg):
    files = []
    for p in iter_files(paths):
        rel = str(p)
        files.append({'path': rel, 'size': p.stat().st_size, 'hash': sha_digest(read_bytes(rel), alg)})
    return {'version': MANIFEST_VERSION, 'algorithm': alg, 'files': files}


def verify_manifest(manifest_path):
    with open(manifest_path, 'r', encoding='utf-8') as fh:
        manifest = json.load(fh)
    alg = manifest['algorithm']
    bad = 0
    for entry in manifest.get('files', []):
        path = entry['path']
        expected = entry['hash']
        if not os.path.exists(path):
            print('MISSING   {}'.format(path))
            bad += 1
            continue
        actual = sha_digest(read_bytes(path), alg)
        if actual != expected:
            print('CHANGED   {}'.format(path))
            bad += 1
        else:
            print('OK        {}'.format(path))
    return bad


def main():
    parser = argparse.ArgumentParser(description='Create or verify hash manifests.')
    sub = parser.add_subparsers(dest='cmd', required=True)

    p_create = sub.add_parser('create')
    p_create.add_argument('paths', nargs='+')
    p_create.add_argument('--alg', default='sha256')
    p_create.add_argument('--output', default='manifest.json')

    p_verify = sub.add_parser('verify')
    p_verify.add_argument('manifest')

    args = parser.parse_args()

    if args.cmd == 'create':
        manifest = create_manifest(args.paths, args.alg)
        with open(args.output, 'w', encoding='utf-8') as fh:
            json.dump(manifest, fh, indent=2, sort_keys=True)
            fh.write('\n')
        print('Wrote {}'.format(args.output))
        return 0
    if args.cmd == 'verify':
        return 1 if verify_manifest(args.manifest) else 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
