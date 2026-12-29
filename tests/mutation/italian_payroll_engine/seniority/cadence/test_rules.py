"""Increments across a change of cadence: Turismo Confesercenti from 2018.

Renewal of 18 July 2018, CNEL 90033, PDF p. 64 (sha256
58c26b5cf30bd09349b5b53e10e7fe8eeffea2310f52ed782aa1632d5f5c5f3c): "(3) Dal
1° gennaio 2018, gli scatti di anzianità vengono riconosciuti con cadenza
quadriennale. (4) Con riferimento al solo scatto di anzianità in corso di
maturazione alla data del 31 dicembre 2017, resta valida la disciplina [...]
come previsto dal CCNL Turismo 4 marzo 2010" (36 months).  Six increments.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.seniority.cadence.rules import (
    count_across_change,
    months_before_change,
)
from italian_payroll_engine.seniority.rules import _resolve_seniority_count

_RULES = load_ccnl(
    "turismo-confesercenti"
).parameters.seniority_increments_by_subsector["pubblici_esercizi"]
_CHANGE = _RULES.cadence_change


def _matured_on(start: date, until: int = 2042) -> list[date]:
    """Return the first months whose run counts one more increment.

    Returns:
        The first day of each month an increment is first paid.
    """
    fact = SeniorityFact.since(start, SenioritySource.EMPLOYER_RECORDS)
    at_change = months_before_change(_CHANGE, fact)
    found: list[date] = []
    previous = 0
    for year in range(start.year, until):
        for month in range(1, 13):
            if date(year, month, 1) < date(start.year, start.month, 1):
                continue
            count = _resolve_seniority_count(
                _RULES,
                "4",
                None,
                fact.months_in_month(year, month),
                months_at_change=at_change,
            )
            if count > previous:
                assert count == previous + 1
                found.append(date(year, month, 1))
            previous = count
    return found


def test_the_pubblici_esercizi_rule_states_the_change() -> None:
    """36 months before 1 January 2018, 48 after, six increments."""
    assert _CHANGE is not None
    assert _CHANGE.previous_cadence_months == 36
    assert _CHANGE.changed_on == date(2018, 1, 1)
    assert (_RULES.cadence_months, _RULES.maximum_count) == (48, 6)


@pytest.mark.parametrize(
    ("start", "expected"),
    [
        (
            date(2012, 3, 1),
            ["2015-03", "2018-03", "2022-03", "2026-03", "2030-03", "2034-03"],
        ),
        (
            date(2017, 1, 1),
            ["2020-01", "2024-01", "2028-01", "2032-01", "2036-01", "2040-01"],
        ),
        (
            date(2018, 1, 1),
            ["2022-01", "2026-01", "2030-01", "2034-01", "2038-01"],
        ),
        (
            date(2015, 1, 1),
            ["2018-01", "2022-01", "2026-01", "2030-01", "2034-01", "2038-01"],
        ),
        (
            date(2014, 12, 31),
            ["2018-01", "2021-01", "2025-01", "2029-01", "2033-01", "2037-01"],
        ),
        (
            date(2017, 12, 15),
            ["2021-01", "2025-01", "2029-01", "2033-01", "2037-01", "2041-01"],
        ),
        (
            date(2017, 12, 31),
            ["2021-01", "2025-01", "2029-01", "2033-01", "2037-01", "2041-01"],
        ),
        (
            date(2018, 1, 2),
            ["2022-02", "2026-02", "2030-02", "2034-02", "2038-02"],
        ),
        (
            date(2003, 6, 1),
            ["2006-06", "2009-06", "2012-06", "2015-06", "2018-06", "2022-06"],
        ),
        (
            date(1995, 1, 1),
            ["1998-01", "2001-01", "2004-01", "2007-01", "2010-01", "2013-01"],
        ),
    ],
    ids=[
        "start-2012-03",
        "start-2017-01",
        "start-2018-01-01",
        "matures-on-the-change",
        "matured-on-the-eve",
        "in-service-zero-months",
        "started-on-the-eve",
        "started-after",
        "fifth-in-progress",
        "all-before",
    ],
)
def test_increments_mature_on_the_old_cadence_until_the_one_in_progress(
    start: date, expected: list[str]
) -> None:
    """Every 36 months to the one in progress on 31 December 2017, then 48."""
    assert [d.isoformat()[:7] for d in _matured_on(start)] == expected


@pytest.mark.parametrize(
    ("months", "at_change", "maximum", "expected"),
    [
        (47, None, 6, 0),
        (48, None, 6, 1),
        (96, None, 6, 2),
        (500, None, 6, 6),
        (35, 0, 6, 0),
        (36, 0, 6, 1),
        (83, 0, 6, 1),
        (84, 0, 6, 2),
        (71, 69, 6, 1),
        (72, 69, 6, 2),
        (119, 69, 6, 2),
        (120, 69, 6, 3),
        (71, 71, 6, 1),
        (72, 71, 6, 2),
        (72, 72, 6, 2),
        (107, 72, 6, 2),
        (108, 72, 6, 3),
        (156, 72, 6, 4),
        (300, 290, 6, 6),
        (300, 290, 9, 8),
        (72, 69, 1, 1),
        (36, 30, 0, 0),
    ],
)
def test_count_across_change(
    months: int, at_change: int | None, maximum: int, expected: int
) -> None:
    """The in-progress increment at the old cadence, the later ones at the new."""
    assert (
        count_across_change(
            months=months,
            cadence_months=48,
            previous_cadence_months=36,
            months_at_change=at_change,
            maximum=maximum,
        )
        == expected
    )


def test_months_before_change_counts_the_eve() -> None:
    """A service from 1 March 2012 has 69 months on 31 December 2017."""
    fact = SeniorityFact.since(date(2012, 3, 1), SenioritySource.PAYSLIP)
    assert months_before_change(_CHANGE, fact) == 69


def test_months_before_change_reads_back_a_fact_of_any_date() -> None:
    """159 months on 1 June 2025 is the service of 1 March 2012."""
    fact = SeniorityFact(159, date(2025, 6, 1), SenioritySource.PAYSLIP)
    assert months_before_change(_CHANGE, fact) == 69


@pytest.mark.parametrize(
    ("start", "expected"),
    [(date(2017, 12, 31), 0), (date(2018, 1, 1), None)],
)
def test_months_before_change_of_a_late_start(
    start: date, expected: int | None
) -> None:
    """A service starting on 1 January 2018 had nothing in progress."""
    fact = SeniorityFact.since(start, SenioritySource.PAYSLIP)
    assert months_before_change(_CHANGE, fact) == expected


def test_months_before_change_without_change_or_fact() -> None:
    """No change or no stated seniority: nothing to read."""
    fact = SeniorityFact.since(date(2012, 3, 1), SenioritySource.PAYSLIP)
    assert months_before_change(None, fact) is None
    assert months_before_change(_CHANGE, None) is None


def test_without_months_at_change_every_increment_is_on_the_new_cadence() -> None:
    """A count with no in-progress increment reads the new cadence only."""
    assert _resolve_seniority_count(_RULES, "4", None, 95) == 1
    assert _resolve_seniority_count(_RULES, "4", None, 96) == 2
