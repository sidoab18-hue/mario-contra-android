#!/usr/bin/env python3
"""
pack.py - assemble the Android payload inside the runner.

Steps
  1. copy the verified ROM into app/src/main/assets/rom/
  2. build dist/payload/ (rom + web shell + manifest + verification)
  3. hash every payload file into dist/verification.json
Gradle then packages this payload into the APK/AAB in the next workflow step.
"""
import hashlib
import json
import os
import shutil
import sys

ROM_SRC = os.environ.get('ROM', 'rom/mario-contra.nes')
ASSETS = 'app/src/main/assets'
PAYLOAD = 'dist/payload'


def sha256(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def main():
    if not os.path.exists(ROM_SRC):
        print(f'FAILED: {ROM_SRC} missing - run tools/fetch_rom.py first')
        return 1
    os.makedirs(f'{ASSETS}/rom', exist_ok=True)
    shutil.copy2(ROM_SRC, f'{ASSETS}/rom/mario-contra.nes')

    shutil.rmtree(PAYLOAD, ignore_errors=True)
    os.makedirs(f'{PAYLOAD}/rom', exist_ok=True)
    shutil.copy2(ROM_SRC, f'{PAYLOAD}/rom/mario-contra.nes')
    shutil.copytree(f'{ASSETS}/web', f'{PAYLOAD}/web', dirs_exist_ok=True)
    shutil.copy2('packaging/android/manifest.json', f'{PAYLOAD}/manifest.json')

    files = []
    for root, _, names in os.walk(PAYLOAD):
        for n in sorted(names):
            p = os.path.join(root, n)
            files.append({'path': os.path.relpath(p, PAYLOAD),
                          'bytes': os.path.getsize(p), 'sha256': sha256(p)})
    report = {'product': 'mario-contra', 'platform': 'android',
              'rom': {'path': 'rom/mario-contra.nes', 'sha256': sha256(ROM_SRC),
                      'bytes': os.path.getsize(ROM_SRC)},
              'payload_files': files}
    os.makedirs('dist', exist_ok=True)
    json.dump(report, open('dist/verification.json', 'w'), indent=1)
    print(json.dumps(report, indent=1)[:1200])
    print(f'payload: {len(files)} files -> {PAYLOAD}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
