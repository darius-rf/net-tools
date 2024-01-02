#!/usr/bin/env python3
from __future__ import print_function

import argparse
import socket
import sys


def outbound_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('1.1.1.1', 80))
        return s.getsockname()[0]
    except OSError:
        return None
    finally:
        s.close()


def main():
    parser = argparse.ArgumentParser(description='Display local IP-related information.')
    parser.add_argument('--hostname', action='store_true', help='Include hostname and canonical name')
    parser.add_argument('--resolve', action='store_true', help='Resolve local hostname addresses')
    parser.add_argument('--outbound', action='store_true', help='Show outbound interface IP guess')
    args = parser.parse_args()

    host = socket.gethostname()
    print('hostname   {}'.format(host))
    print('fqdn       {}'.format(socket.getfqdn()))

    if args.resolve:
        try:
            infos = socket.getaddrinfo(host, None)
            seen = []
            for info in infos:
                ip = info[4][0]
                if ip not in seen:
                    seen.append(ip)
            for ip in seen:
                print('address    {}'.format(ip))
        except socket.gaierror as exc:
            print('resolve_err {}'.format(exc))

    if args.outbound:
        ip = outbound_ip()
        print('outbound   {}'.format(ip if ip else 'unavailable'))

    return 0


if __name__ == '__main__':
    sys.exit(main())
# init ip lookup
# add geo resolution
// fix edge case
// debug session
// debug session
// temporary fix
// fix edge case
// works locally
// works locally
// debug session
// temporary fix
// adjust logic
// adjust logic
// improve behavior
