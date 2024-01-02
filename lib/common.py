from __future__ import print_function

import base64
import datetime as _dt
import errno
import hashlib
import json
import os
import re
import shlex
import socket
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse


def repo_root():
    return Path(__file__).resolve().parent.parent


def eprint(*args, **kwargs):
    kwargs.setdefault('file', sys.stderr)
    print(*args, **kwargs)


def read_text(path=None):
    if path in (None, '-', ''):
        data = sys.stdin.read()
        return data
    with open(path, 'r', encoding='utf-8', errors='replace') as fh:
        return fh.read()


def read_bytes(path=None):
    if path in (None, '-', ''):
        return sys.stdin.buffer.read()
    with open(path, 'rb') as fh:
        return fh.read()


def write_text(path, text):
    if path in (None, '-', ''):
        sys.stdout.write(text)
        return
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)


def write_bytes(path, data):
    if path in (None, '-', ''):
        sys.stdout.buffer.write(data)
        return
    with open(path, 'wb') as fh:
        fh.write(data)


def parse_host_port(value, default_port=None):
    if ':' in value and not value.startswith('['):
        host, port = value.rsplit(':', 1)
        if port.isdigit():
            return host, int(port)
    return value, default_port


def human_size(num):
    num = float(num)
    units = ['B', 'KB', 'MB', 'GB', 'TB', 'PB']
    for unit in units:
        if abs(num) < 1024.0:
            return '{:.2f} {}'.format(num, unit) if unit != 'B' else '{:.0f} {}'.format(num, unit)
        num /= 1024.0
    return '{:.2f} EB'.format(num)


def human_duration(seconds):
    ms = seconds * 1000.0
    if ms < 1000:
        return '{:.0f} ms'.format(ms)
    return '{:.2f} s'.format(seconds)


def load_env_file(path):
    values = {}
    for raw in read_text(path).splitlines():
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        if line.startswith('export '):
            line = line[7:].lstrip()
        if '=' not in line:
            continue
        key, value = line.split('=', 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        values[key] = value
    return values


def parse_headers(values):
    headers = {}
    for item in values or []:
        if ':' not in item:
            continue
        k, v = item.split(':', 1)
        headers[k.strip()] = v.strip()
    return headers


def parse_kv_pairs(values):
    result = {}
    for item in values or []:
        if '=' not in item:
            continue
        k, v = item.split('=', 1)
        result[k.strip()] = v.strip()
    return result


def json_load(text):
    return json.loads(text)


def json_dump(obj, indent=2, sort_keys=True):
    return json.dumps(obj, indent=indent, sort_keys=sort_keys, ensure_ascii=False)


def sha_digest(data, alg='sha256'):
    h = hashlib.new(alg)
    h.update(data)
    return h.hexdigest()


def iter_files(paths, recursive=True):
    for item in paths:
        p = Path(item)
        if p.is_dir():
            if recursive:
                for child in p.rglob('*'):
                    if child.is_file():
                        yield child
            else:
                for child in p.iterdir():
                    if child.is_file():
                        yield child
        elif p.is_file():
            yield p


def utc_now():
    return _dt.datetime.now(_dt.timezone.utc)


def parse_timestamp(value):
    value = value.strip()
    if re.fullmatch(r'-?\d+(?:\.\d+)?', value):
        return _dt.datetime.fromtimestamp(float(value), tz=_dt.timezone.utc)
    cleaned = value.replace('Z', '+00:00')
    dt = _dt.datetime.fromisoformat(cleaned)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=_dt.timezone.utc)
    return dt.astimezone(_dt.timezone.utc)


def format_timestamp(dt, local=False):
    if local:
        return dt.astimezone().isoformat()
    return dt.astimezone(_dt.timezone.utc).isoformat().replace('+00:00', 'Z')


def which(cmd):
    from shutil import which as _which
    return _which(cmd)


def run_command(cmd, check=False, capture=True):
    if isinstance(cmd, str):
        shell = True
    else:
        shell = False
    proc = subprocess.run(
        cmd,
        shell=shell,
        check=check,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
        text=True,
        encoding='utf-8',
        errors='replace',
    )
    return proc


def split_words(value):
    return shlex.split(value)


def is_stdin_piped():
    return not sys.stdin.isatty()
