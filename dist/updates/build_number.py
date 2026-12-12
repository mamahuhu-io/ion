#!/usr/bin/env python3
"""Keep release build numbers increasing after the public history starts fresh."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def build_number(count, offset):
    if not isinstance(count, int) or not isinstance(offset, int) or count < 1 or offset < 0:
        raise ValueError('Expected a positive commit count and a nonnegative build offset')
    value = count + offset
    if value >= 65535:
        raise ValueError('Build number exceeds the supported .NET assembly range')
    return value


if __name__ == '__main__':
    count = int(subprocess.check_output(['git', 'rev-list', '--first-parent', '--count', 'HEAD'], cwd=ROOT, text=True))
    offset = int((ROOT / 'dist/updates/build-number-offset').read_text().strip())
    print(build_number(count, offset))
