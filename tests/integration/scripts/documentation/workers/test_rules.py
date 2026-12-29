"""The CCNLs of every page follow the workers they cover."""

from __future__ import annotations

import pytest

from scripts.documentation.workers.rules import by_workers, workers, workers_text


@pytest.mark.parametrize(
    ("text", "expected", "printed"),
    [
        ("~120k", 120_000, "circa 120.000"),
        ("35533", 35_533, "35.533"),
        ("~1.2M", 1_200_000, "circa 1.200.000"),
        ("", 0, "-"),
        (None, 0, "-"),
    ],
)
def test_a_number_is_read_and_printed(
    text: object, expected: int, printed: str
) -> None:
    """Thousands, millions, plain numbers, nothing."""
    assert workers(text) == expected
    assert workers_text(text) == printed


def test_the_largest_comes_first_and_an_unknown_one_last() -> None:
    """CNEL report of 31 December 2023: H011 2,353,179, C011 1,584,560, K461 3,950."""
    slugs = [
        "not-bundled",
        "aziende-termali-federterme",
        "metalmeccanico-federmeccanica",
        "commercio-confcommercio",
    ]
    assert sorted(slugs, key=by_workers) == slugs[::-1]
