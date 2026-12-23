"""The live checker must work against `docker compose up` with no extra setup."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _match(path: str, pattern: str) -> str:
    found = re.search(pattern, (ROOT / path).read_text(encoding="utf-8"))
    assert found is not None, f"{pattern!r} not found in {path}"
    return found.group(1)


def test_checker_default_secret_matches_compose() -> None:
    compose = _match("compose.yaml", r"IDENTITY_SHARED_SECRET:\s*(\S+)")
    checker = _match("tools/e2e_check.py", r'"IDENTITY_SHARED_SECRET",\s*"([^"]+)"')
    assert checker == compose
