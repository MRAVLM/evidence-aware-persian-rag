#!/usr/bin/env python3
"""Run the repository reconciliation checks from inside the release bundle."""
from __future__ import annotations

import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

runpy.run_module("src.reconciliation_checks", run_name="__main__", alter_sys=True)
