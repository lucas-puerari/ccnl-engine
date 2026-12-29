"""Signed AFAM agreement of 2005, art. 69(3), (5)-(6), pp. 54-55.

Technical/administrative staff in a fixed-term vacant post for the entire
academic year receive CIA from hire. A didactic-term appointment receives
it for at most ten months of each academic year; a part month is paid at
one thirtieth per day. For a 2026 assistant, CIA is EUR 126.98 monthly.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("afam-aran")


def _cia(
    month: int, role: str | None, *, hired: date = date(2025, 11, 1)
) -> tuple[list[Decimal], list[str]]:
    """Return the monthly CIA and unresolved fact codes of an assistant.

    Returns:
        The monthly CIA and issue codes of the run.
    """
    result = commercio_run(
        ccnl_id="afam-aran",
        level_code="ASSISTENTE",
        month=month,
        contract_type=FixedTerm(),
        roles=frozenset() if role is None else frozenset({role}),
        employment_period=EmploymentPeriod(hired),
    )
    return amounts(result, "allowance_CIA"), [i.code for i in result.issues]


def test_eligible_academic_year_vacancy() -> None:
    """Art. 69(3)(a), p. 55: the whole EUR 126.98 is due in September."""
    assert _cia(9, "academic_year_vacant_appointment")[0] == [Decimal("126.98")]


def test_didactic_ten_months() -> None:
    """Art. 69(3)(b), p. 55: Nov-Aug = 10 months, September pays EUR 0.

    The new academic year begins November 1 and restarts the entitlement.
    """
    role = "didactic_term_appointment"
    assert _cia(8, role)[0] == [Decimal("126.98")]
    assert _cia(9, role)[0] == []
    assert _cia(11, role)[0] == [Decimal("126.98")]


def test_part_of_tenth_month() -> None:
    """Art. 69(6), p. 55: Nov 15 start, Sep 1-14 = 14/30 of 126.98.

    126.98 * 14 / 30 = 59.2573, EUR 59.26 after rounding.
    """
    assert _cia(9, "didactic_term_appointment", hired=date(2025, 11, 15))[0] == [
        Decimal("59.26")
    ]


def test_unknown_appointment_pays_only_certain_salary() -> None:
    """Art. 69(3), p. 55: no appointment, no CIA; request the role."""
    paid, issues = _cia(3, None)
    assert paid == []
    assert "fixed_term_appointment_allowance" in issues
