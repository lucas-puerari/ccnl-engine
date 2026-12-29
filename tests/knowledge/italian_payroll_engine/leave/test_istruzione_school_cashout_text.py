"""School 2019-2021 Art. 38 and Joint Declaration 2 p. 59; 2007 Art. 13 p. 23.

A full March 2026 earns 30/12 = 2.5 days. The existing school
absence day is 1/30 of the monthly pay (a derived reading, not an
explicit school cash-out rate). EUR 1,514.59 tabellare (2025-2027
Table A1) plus EUR 88.80 CIA (Table A5 p. 17) gives
2.5 x 1,603.39 / 30 = EUR 133.62.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    Permanent,
    TerminationCause,
)
from italian_payroll_engine.period.results import PeriodResult
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def _end(
    eligible: bool | None, *, fixed: bool = False, probation: bool = False
) -> PeriodResult:
    return commercio_run(
        ccnl_id="istruzione-ricerca-aran",
        level_code="COLLABORATORE_SCOLASTICO",
        employment_period=EmploymentPeriod(
            date(2026, 3, 1),
            date(2026, 3, 31),
            ended_by=TerminationCause.RESIGNATION,
            leave_cashout_eligible=eligible,
            probation_until=date(2026, 3, 31) if probation else None,
        ),
        contract_type=(
            FixedTerm(naspi_exclusion=NaspiExclusion.PUBLIC_ADMINISTRATION)
            if fixed
            else Permanent()
        ),
    )


def _paid(result: PeriodResult) -> Decimal:
    return sum(
        (
            item.amount
            for item in result.pay_items
            if str(item.item_id).startswith("leave_ferie_")
        ),
        Decimal(0),
    )


@pytest.mark.parametrize("eligible", [None, False])
def test_no_declared_qualifying_cause_no_cashout(eligible: bool | None) -> None:
    """Art. 38 and Joint Declaration 2 p. 59: default is no payment."""
    result = _end(eligible)
    assert _paid(result) == Decimal(0)
    assert any(
        i.code == "leave_cashout_eligibility_not_declared" for i in result.issues
    )


def test_declared_non_attributable_impossibility_pays() -> None:
    """Art. 38 p. 59: 2.5 days x (1,514.59 + 88.80)/30 = 133.62."""
    result = _end(True)
    assert _paid(result) == Decimal("133.62")
    assert not any(
        i.code == "leave_cashout_eligibility_not_declared" for i in result.issues
    )


@pytest.mark.parametrize(("fixed", "probation"), [(True, False), (False, True)])
def test_eligible_short_term_or_probation_exit(fixed: bool, probation: bool) -> None:
    """Art. 82 c. 5 PDF p. 75 denies CIA to a short fixed-term worker.

    Fixed term: 2.5 x EUR 1,514.59 / 30 = EUR 126.22; permanent
    probation: 2.5 x (EUR 1,514.59 + EUR 88.80) / 30 = EUR 133.62.
    """
    expected = "126.22" if fixed else "133.62"
    assert _paid(_end(True, fixed=fixed, probation=probation)) == Decimal(expected)
