"""Shared pytest fixtures: repository root, canonical engine on sys.path."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CODE = ROOT / "workflow" / "code"
os.environ.setdefault("MPLBACKEND", "Agg")
for p in (str(CODE), str(ROOT / "python")):
    if p not in sys.path:
        sys.path.insert(0, p)


@pytest.fixture(scope="session")
def root() -> Path:
    return ROOT
