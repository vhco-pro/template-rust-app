#!/usr/bin/env python3
"""Run the same released components as hosted Rust CI on Linux x86_64."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def run(*args, cwd=ROOT, env=None):
    return subprocess.run(args, cwd=cwd, env=env, check=True)


def pin(file, name):
    source = file.read_text()
    matches = re.findall(rf'\buses:\s*vhco-pro/{re.escape(name)}@([0-9a-f]{{40}})\b', source)
    if len(matches) != 1:
        raise ValueError(f'Expected exactly one immutable {name} pin in {file}')
    return matches[0]


def component(name, sha):
    destination = ROOT / '.tools/components' / name / sha
    if not (destination / '.git').is_dir():
        destination.mkdir(parents=True, exist_ok=True)
        run('git', 'init', '-q', cwd=destination)
        run('git', 'remote', 'add', 'origin', f'https://github.com/vhco-pro/{name}.git', cwd=destination)
    if subprocess.run(['git', 'cat-file', '-e', f'{sha}^{{commit}}'], cwd=destination, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        run('git', 'fetch', '--depth=1', '--no-tags', 'origin', sha, cwd=destination)
    run('git', 'checkout', '--detach', sha, cwd=destination)
    actual = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=destination, text=True).strip()
    if actual != sha:
        raise ValueError(f'Unexpected checked-out commit for {name}')
    dirty = subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=all'], cwd=destination, text=True)
    if dirty:
        raise ValueError(f'Modified cached component {name}; remove its ignored cache directory and retry')
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--private', action='store_true', help='also run the report-only source scanner')
    args = parser.parse_args()
    run(sys.executable, str(ROOT / "scripts/check-release-pin.py"))
    ci = component('rust-ci-action', pin(ROOT / '.github/workflows/rust-checks.yml', 'rust-ci-action'))
    setup = component('setup-rust-action', pin(ci / 'action.yml', 'setup-rust-action'))
    cargo_home = ROOT / '.tools/cargo'
    rustup_home = ROOT / '.tools/rustup'
    tools = ROOT / '.tools/bin'
    downloads = ROOT / '.tools/downloads'
    environment = {**os.environ, 'CARGO_HOME': str(cargo_home), 'RUSTUP_HOME': str(rustup_home),
                   'PATH': os.pathsep.join([str(tools), str(cargo_home / 'bin'), os.environ['PATH']]),
                   'RUST_CI_SOURCE_SCAN': str(args.private).lower()}
    run(sys.executable, str(setup / 'scripts/setup.py'), '--toolchain-file', 'rust-toolchain.toml', '--cache', str(downloads), env=environment)
    run(sys.executable, str(ci / 'scripts/install-tools.py'), '--cache', str(downloads), '--bin-dir', str(tools), env=environment)
    run(sys.executable, str(ci / 'scripts/verify.py'), env=environment)


if __name__ == '__main__':
    main()
