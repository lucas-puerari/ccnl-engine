"""Italian labels for the economic institutes in the contract census."""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path
from typing import Any

from italian_payroll_engine.agreement.census.loaders import load_census

LABELS_PATH = Path(__file__).with_name("institutes.json")


@cache
def institute_labels() -> dict[str, dict[str, str]]:
    """Load the checked-in mapping of institute names to Italian labels.

    Returns:
        The labels keyed by census institute identifier.
    """
    result: dict[str, dict[str, str]] = json.loads(
        LABELS_PATH.read_text(encoding="utf-8")
    )
    return result


def require_labels(
    institutes: set[str], labels: dict[str, dict[str, str]] | None = None
) -> None:
    """Reject every institute for which a topic or label is missing.

    Raises:
        ValueError: If an institute has no topic or label.
    """
    mapping = institute_labels() if labels is None else labels
    for institute in sorted(institutes):
        entry = mapping.get(institute, {})
        if not entry.get("topic") or not entry.get("label"):
            message = f"Missing Italian label for institute: {institute}"
            raise ValueError(message)


def validate_census_labels(ccnl_id: str) -> None:
    """Require Italian labels for every institute in a CCNL census."""
    census: Any = load_census(ccnl_id)
    if census is not None:
        require_labels({row.institute for row in census.requirements})
