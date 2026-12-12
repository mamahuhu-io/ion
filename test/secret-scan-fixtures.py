#!/usr/bin/env python3
"""Ensure reviewed fixture exceptions cannot hide new credentials in those files."""
import argparse
import json
from pathlib import Path
import random
import string
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PATHS = [
    'android/platform/src/main/java/io/mamahuhu/ion/platform/PrivateKeyInspector.kt',
    'src/input/Binding.zig',
    'src/terminal/snapshot/terminal.zig',
    'test/macos/ios-private-key-format-tests.swift',
    'test/macos/ssh-vault-v1-vector.json',
    'test/windows/ssh-bridge/auto_directory_shell_checks.py',
    'vendor/nerd-fonts/font-patcher.py',
]

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('gitleaks')
args = parser.parse_args()
with tempfile.TemporaryDirectory(prefix='ion-secret-scan-control-') as temporary:
    directory = Path(temporary)
    generator = random.Random(2026)
    for name in PATHS:
        target = directory / name
        target.parent.mkdir(parents=True, exist_ok=True)
        synthetic = 'gh' + 'p_' + ''.join(generator.choices(string.ascii_letters + string.digits, k=36))
        target.write_text('token = "' + synthetic + '"\n')
    report = directory / 'redacted.json'
    result = subprocess.run([args.gitleaks, 'dir', str(directory), '--config', str(ROOT / '.gitleaks.toml'),
                             '--no-banner', '--redact=100', '--report-format=json', '--report-path', str(report)],
                            capture_output=True, text=True)
    if result.returncode != 1 or not report.is_file():
        raise SystemExit('Secret scanner did not detect the synthetic credential controls')
    found = {Path(item['File']).relative_to(directory).as_posix() for item in json.loads(report.read_text())}
    if found != set(PATHS):
        raise SystemExit('A reviewed fixture path incorrectly suppresses new credential values')
print('PASS: new credential controls detected in every reviewed fixture path (values withheld)')
