#!/usr/bin/env python3
"""Read-only structural probe for NetEase PCK/WPK containers and SKPW indexes.

Purpose: before any unpacking/decryption work, tell the operator exactly what
kind of container a file is, where the encrypted vs. plaintext regions are, and
whether an embedded or sidecar index is reachable. It never writes, never
guesses a key, and never unpacks.

Usage:
    python3 wpk_probe.py FILE [FILE ...] [--json] [--ascii-min 6]

Observed containers (measured on 阴阳师 2026-12 build):
    .wpk  magic 50 43 01 00  ("PC\\x01\\x00", PCK v1)  -> body high-entropy
    .idx  magic 53 4b 50 57  ("SKPW")                  -> record-structured
"""

import collections
import json
import math
import os
import struct
import sys


def shannon(data):
    if not data:
        return 0.0
    counts = collections.Counter(data)
    n = float(len(data))
    h = 0.0
    for c in counts.values():
        p = c / n
        h -= p * math.log2(p)
    return h


def block_entropy(data, block=4096):
    """List of (offset, entropy) per block, so plaintext islands show up."""
    out = []
    for i in range(0, len(data), block):
        out.append((i, round(shannon(data[i:i + block]), 3)))
    return out


def printable_runs(data, min_len=6):
    runs = []
    cur = []
    for i, b in enumerate(data):
        if 0x20 <= b < 0x7F:
            cur.append((i, b))
        else:
            if len(cur) >= min_len:
                runs.append((cur[0][0], bytes(b for _, b in cur).decode('ascii', 'replace')))
            cur = []
    if len(cur) >= min_len:
        runs.append((cur[0][0], bytes(b for _, b in cur).decode('ascii', 'replace')))
    return runs


def find_magic(data, magic, limit=None):
    """All offsets of a byte magic, bounded."""
    pos = []
    start = 0
    limit = limit or len(data)
    while True:
        i = data.find(magic, start, limit)
        if i < 0:
            break
        pos.append(i)
        start = i + 1
    return pos


def describe(path):
    data = open(path, 'rb').read()
    size = len(data)
    rep = {
        'path': path,
        'size': size,
        'magic': data[:4].hex(' '),
        'container': 'unknown',
        'entropy_total': round(shannon(data), 3),
    }

    magic4 = data[:4]
    if magic4 == b'PC\x01\x00':
        rep['container'] = 'PCK_v1'
        rep['version'] = struct.unpack('<H', data[2:4])[0]
    elif magic4 == b'SKPW':
        rep['container'] = 'SKPW_index'
    elif magic4[:2] == b'PC':
        rep['container'] = 'PCK_unknown_version'

    # entropy profile: header (first 256) vs body
    rep['entropy_header'] = round(shannon(data[:256]), 3)
    rep['entropy_body'] = round(shannon(data[256:]) if size > 256 else 0.0, 3)
    blocks = block_entropy(data)
    low = [o for o, h in blocks if h < 6.0]
    rep['low_entropy_offsets'] = low[:32]
    rep['low_entropy_count'] = len(low)

    # any embedded index magic
    rep['skpw_offsets'] = find_magic(data, b'SKPW')[:8]

    if rep['container'] == 'SKPW_index' and size >= 16:
        rep['index_header'] = {
            'u32_0': struct.unpack('<I', data[4:8])[0],
            'u32_1': struct.unpack('<I', data[8:12])[0],
            'u32_2': struct.unpack('<I', data[12:16])[0],
            'filler_hex': data[16:32].hex(' '),
        }
        rep['record_stride_candidates'] = _stride_candidates(data)

    rep['printable_runs'] = [(o, s) for o, s in printable_runs(data, 6)][:40]
    return rep


def _stride_candidates(data, header=32, max_stride=512):
    """Heuristic: test strides for 'many records share zero padding' patterns.

    For each candidate stride, count how many records start with a small
    uint32 followed by at least one zero byte. A real fixed-size record index
    clusters strongly on its true stride.
    """
    candidates = []
    body = data[header:]
    for stride in range(8, max_stride + 1, 4):
        hits = 0
        checked = 0
        i = 0
        while i + 4 <= len(body):
            v = struct.unpack('<I', body[i:i + 4])[0]
            tail = body[i + 4:i + stride]
            zeros = tail.count(0)
            # a plausible record: small-ish value + some zero bytes in the row
            if v < (1 << 24) and zeros >= 2:
                hits += 1
            checked += 1
            i += stride
            if checked >= 128:
                break
        if checked >= 32 and hits / checked >= 0.4:
            candidates.append({'stride': stride, 'hit_ratio': round(hits / checked, 3)})
    return candidates[:16]


def main(argv):
    paths = [a for a in argv if not a.startswith('--')]
    as_json = '--json' in argv
    ascii_min = 6
    for i, a in enumerate(argv):
        if a == '--ascii-min' and i + 1 < len(argv):
            ascii_min = int(argv[i + 1])
    if not paths:
        print(__doc__)
        return 2
    reports = [describe(p) for p in paths]
    if as_json:
        print(json.dumps(reports, ensure_ascii=False, indent=2))
        return 0
    for r in reports:
        print('=' * 72)
        print('{}  ({} bytes)'.format(r['path'], r['size']))
        print('  container          : {}'.format(r['container']))
        print('  magic              : {}'.format(r['magic']))
        print('  entropy total      : {:.3f} (header {:.3f} / body {:.3f})'.format(
            r['entropy_total'], r['entropy_header'], r['entropy_body']))
        print('  low-entropy blocks : {}  first offsets {}'.format(
            r['low_entropy_count'], r['low_entropy_offsets']))
        print('  embedded SKPW      : {}'.format(r['skpw_offsets']))
        if 'index_header' in r:
            print('  index header       : {}'.format(r['index_header']))
            print('  stride candidates  : {}'.format(r['record_stride_candidates']))
        if r['printable_runs']:
            print('  printable runs     :')
            for off, s in r['printable_runs']:
                print('    {:8d}  {}'.format(off, s[:72]))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
