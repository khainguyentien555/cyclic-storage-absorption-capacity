"""
Shared helpers for the repository-level tooling in ``python/``.

The canonical computational workflow lives in ``workflow/`` and is preserved
byte-for-byte from the frozen research snapshot. Nothing in this module
modifies it; the helpers only locate the repository root and make the
canonical engine importable.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def parse_root(parser: argparse.ArgumentParser) -> tuple[Path, argparse.Namespace]:
    args = parser.parse_args()
    root = Path(args.root).resolve()
    if not (root / "VERSION").is_file():
        sys.exit(f"ERROR: {root} does not look like the repository root (VERSION missing).")
    return root, args


def make_parser(description: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument(
        "--root",
        default=str(REPO_ROOT),
        help="Repository root to operate on (default: the repository containing this script).",
    )
    return parser


def use_canonical_code(root: Path, code_dir: Path | None = None) -> Path:
    """Put the canonical engine directory first on ``sys.path`` and return it."""
    code = Path(code_dir) if code_dir else root / "workflow" / "code"
    if not (code / "csac_engine.py").is_file():
        sys.exit(f"ERROR: canonical engine not found in {code}")
    sys.path.insert(0, str(code))
    return code


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def rel(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def read_version(root: Path) -> str:
    return (root / "VERSION").read_text(encoding="utf-8").strip()


os.environ.setdefault("MPLBACKEND", "Agg")
