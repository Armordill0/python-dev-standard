"""
Name:
    core_env

Description:
    Shared environment-variable readers with strict whitespace stripping.

Requires:
    None

Remarks:
    Strips trailing newlines caused by PowerShell pipe inputs into secrets.

Version:
    v1.1.0 (2026/12/18) [@Armordill0] Add standard compact header and import groups
"""

from __future__ import annotations

# Standard library
import os


def get_env(name: str, default: str = "") -> str:
    """Return a stripped environment variable value or default when unset."""
    raw = os.environ.get(name)
    if raw is None:
        return default.strip()
    return raw.strip()


def get_bool_env(name: str, default: bool = False) -> bool:
    """Parse a boolean environment variable safely."""
    raw = get_env(name)
    if not raw:
        return default
    lowered = raw.lower()
    if lowered in {"1", "true", "yes", "on"}:
        return True
    if lowered in {"0", "false", "no", "off"}:
        return False
    return default


def get_int_env(name: str, default: int) -> int:
    """Parse an integer environment variable, returning default on invalid input."""
    raw = get_env(name)
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def get_csv_env(name: str, *, lowercase: bool = False) -> tuple[str, ...]:
    """Parse a comma-separated environment variable into a deduplicated tuple."""
    raw = get_env(name)
    if not raw:
        return ()
    items: list[str] = []
    seen: set[str] = set()
    for part in raw.split(","):
        cleaned = part.strip()
        if lowercase:
            cleaned = cleaned.lower()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            items.append(cleaned)
    return tuple(items)
