#!/usr/bin/env python3
"""
headless_check.py - verifies the Android payload without an emulator:
  * manifest / verification.json consistency (hashes match the files on disk)
  * the ROM contract holds inside the payload
  * the web shell references the ROM path that the payload actually ships
  * the touch controls expose A, B, SELECT, LEFT, RIGHT
Writes android_payload_report.json and exits non-zero on any mismatch.
"""
import hashlib
import json
import os
import re
import sys

PAYLOAD = os.environ.get('PAYLOAD', 'dist/payload')


def main():
    errs = []
    if not os.path.isdir(PAYLOAD):
        print(f'FAILED: payload directory {PAYLOAD} does not exist')
        return 1
    ver = json.load(open('dist/verification.json'))
    checked = 0
    for f in ver['payload_files']:
        p = os.path.join(PAYLOAD, f['path'])
        if not os.path.exists(p):
            errs.append(f'missing payload file {f["path"]}')
            continue
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        if h != f['sha256']:
            errs.append(f'hash mismatch for {f["path"]}')
        checked += 1

    rom = os.path.join(PAYLOAD, 'rom/mario-contra.nes')
    if not os.path.exists(rom):
        errs.append('ROM missing from the payload')
        data = b''
    else:
        data = open(rom, 'rb').read()
        # NROM-256: 16 + 32768 + 8192 = 40976 bytes
        if len(data) != 40976:
            errs.append(f'ROM size {len(data)} != 40976 (NROM-256)')
        if data[:4] != b'NES\x1a':
            errs.append('ROM magic is not NES\\x1a')
        if data[4] * 16384 != 32768 or data[5] * 8192 != 8192:
            errs.append('ROM bank geometry is not 16 KiB PRG / 8 KiB CHR')

    html_path = os.path.join(PAYLOAD, 'web/index.html')
    html = open(html_path, encoding='utf-8').read() if os.path.exists(html_path) else ''
    if 'mario-contra.nes' not in html:
        errs.append('web shell does not reference mario-contra.nes')
    for btn in ('data-btn="a"', 'data-btn="b"', 'data-btn="select"',
                'data-btn="left"', 'data-btn="right"'):
        if btn not in html:
            errs.append(f'web shell is missing the control {btn}')
    if 'nesBus' not in html:
        errs.append('web shell does not expose the nesBus binding')

    report = {'payload': PAYLOAD, 'files_checked': checked,
              'rom_sha256': hashlib.sha256(data).hexdigest() if data else None,
              'controls': ['a', 'b', 'select', 'left', 'right'],
              'errors': errs}
    json.dump(report, open('android_payload_report.json', 'w'), indent=1)
    print(json.dumps(report, indent=1))
    return 0 if not errs else 1


if __name__ == '__main__':
    sys.exit(main())
