#!/usr/bin/env python3
from __future__ import print_function

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import argparse
import concurrent.futures as futures
import socket
import sys
import time

from lib.common import human_duration, parse_host_port, eprint


def parse_ports(spec):
    ports = set()
    for part in spec.split(','):
        part = part.strip()
        if not part:
            continue
        if '-' in part:
            a, b = part.split('-', 1)
            start = int(a)
            end = int(b)
            if end < start:
                start, end = end, start
            for p in range(start, end + 1):
                ports.add(p)
        else:
            ports.add(int(part))
    return sorted(p for p in ports if 1 <= p <= 65535)


def scan_one(host, port, timeout):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return port, True, None
    except socket.timeout:
        return port, False, 'timeout'
    except OSError as exc:
        return port, False, exc


def main():
    parser = argparse.ArgumentParser(description='TCP connect scanner.')
    parser.add_argument('host', help='Target host')
    parser.add_argument('--ports', default='1-1024', help='Comma-separated ports and ranges, default: 1-1024')
    parser.add_argument('--timeout', type=float, default=0.4, help='Socket timeout in seconds')
    parser.add_argument('--workers', type=int, default=64, help='Parallel workers')
    parser.add_argument('--show-closed', action='store_true', help='Print closed ports too')
    args = parser.parse_args()

    host, default_port = parse_host_port(args.host)
    if default_port is not None:
        ports = [default_port]
    else:
        ports = parse_ports(args.ports)

    start = time.time()
    open_ports = []
    with futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        for port, ok, err in pool.map(lambda p: scan_one(host, p, args.timeout), ports):
            if ok:
                open_ports.append(port)
                print('{:>5} open'.format(port))
            elif args.show_closed:
                print('{:>5} closed {}'.format(port, err))

    print('Scanned {} ports in {}'.format(len(ports), human_duration(time.time() - start)))
    if open_ports:
        print('Open: {}'.format(', '.join(str(p) for p in open_ports)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
