"""
Single definition of the archival checksum scope and of file roles.

Used by ``generate_checksums.py`` (maintenance) and ``verify_checksums.py``
(validation) so that the two can never disagree on which files are protected.
"""
from __future__ import annotations

from pathlib import Path

# Directories/files whose every file must appear in checksums/REFERENCE_SHA256SUMS.txt
COVERED_DIRS = (
    "workflow", "python", "tests", "data", "config", "environment",
    "results/reference", "figures/reference", "figures/source",
)
COVERED_FILES = ("VERSION", "CITATION.cff", "citation.bib", "requirements.txt", "LICENSE", "LICENSE-CC-BY-4.0.md")

# Never hashed: runtime outputs, caches, the manifest itself
EXCLUDED_PARTS = {"__pycache__", ".pytest_cache", ".git"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo"}


def in_scope(rel: str) -> bool:
    p = Path(rel)
    if any(part in EXCLUDED_PARTS for part in p.parts) or p.suffix in EXCLUDED_SUFFIXES:
        return False
    if rel in COVERED_FILES:
        return True
    return any(rel == d or rel.startswith(d + "/") for d in COVERED_DIRS)


def scoped_files(root: Path) -> list[str]:
    out = []
    for p in root.rglob("*"):
        if p.is_file():
            rel = p.relative_to(root).as_posix()
            if in_scope(rel):
                out.append(rel)
    # deterministic, locale-independent ordering (byte order of UTF-8 paths)
    return sorted(out, key=lambda s: s.encode("utf-8"))


ROLE_RULES = [
    ("workflow/code/", "canonical source code (numerical engine and manuscript scripts)", "CONFIRMED_CANONICAL"),
    ("workflow/data_export/", "canonical source code (figure-table export)", "CONFIRMED_CANONICAL"),
    ("workflow/fig0", "canonical source code (figure scripts)", "CONFIRMED_CANONICAL"),
    ("workflow/", "canonical source code (build driver, validator, style)", "CONFIRMED_CANONICAL"),
    ("results/reference/figure_data/", "frozen canonical numerical output (figure tables)", "CONFIRMED_CANONICAL"),
    ("results/reference/benchmark/", "frozen canonical numerical output (AC benchmark arrays)", "CONFIRMED_CANONICAL"),
    ("results/reference/canonical_build/", "canonical execution record (2026-09-12 build log and validator report)", "CONFIRMED_CANONICAL"),
    ("results/reference/", "reference documentation", "PACKAGING"),
    ("figures/reference/generated/", "reference figure produced by the canonical scripts", "CONFIRMED_CANONICAL"),
    ("figures/reference/manuscript_final/", "final manuscript figure as submitted (manually composed)", "CONFIRMED_CANONICAL"),
    ("figures/reference/", "reference documentation", "PACKAGING"),
    ("figures/source/", "editable figure-composition source", "CONFIRMED_CANONICAL"),
    ("data/published/", "manuscript-transcribed numerical anchors (independent expected values)", "PACKAGING"),
    ("data/", "machine-readable mirror of canonical input data", "PACKAGING"),
    ("config/", "machine-readable study configuration / experiment manifest", "PACKAGING"),
    ("python/", "repository validation and replay tooling (new, v1.0.0)", "PACKAGING"),
    ("tests/", "independent numerical tests (new, v1.0.0)", "PACKAGING"),
    ("environment/", "computational-environment record", "PACKAGING"),
]


def role_of(rel: str) -> tuple[str, str]:
    if rel in COVERED_FILES:
        return "release metadata", "PACKAGING"
    for prefix, role, status in ROLE_RULES:
        if rel.startswith(prefix):
            return role, status
    return "documentation / repository configuration", "PACKAGING"
