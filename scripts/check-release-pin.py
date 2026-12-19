#!/usr/bin/env python3
"""Keep the shared release workflow and its helper implementation on one SHA."""

from pathlib import Path
import re

source = (Path(__file__).resolve().parents[1] / '.github/workflows/rust-cd.yml').read_text()
workflow = re.findall(r'uses:\s*vhco-pro/rust-release-workflow/\.github/workflows/rust-release\.yml@([0-9a-f]{40})\b', source)
implementation = re.findall(r'implementation-ref:\s*([0-9a-f]{40})\b', source)
if len(workflow) != 1 or workflow != implementation:
    raise SystemExit('The release workflow and implementation-ref must have the same immutable commit SHA.')
