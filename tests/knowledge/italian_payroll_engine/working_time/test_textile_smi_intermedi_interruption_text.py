"""Art. 97, signed 2022 PDF p. 100: employer-ordered non-CIG downtime.

It cannot reduce an intermediate's monthly pay. Renewal PDF p. 27 abrogates
chapter III on 1 January 2025. Its p. 37 gives December 2024 level 3
monthly ERN of EUR 1,798.45. Eight lost hours of 176 would otherwise
cost 8 x 1,798.45 / 176 = EUR 81.75; Art. 97 retains EUR 81.75.
The period payroll supports fiscal years from 2026; these historical
hours are tested at the absence calculation layer instead.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.named.rules import unpaid_part
from italian_payroll_engine.absence.named.validators import within_their_clause
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

pytestmark = pytest.mark.census("tessile-smi")


def _interruption(day: date) -> AbsenceEvent:
    return AbsenceEvent(
        day, Decimal(8), no_pay_due=False, reason="intermedi_employer_interruption"
    )


def test_intermediate_keeps_full_monthly_pay_on_employer_interruption() -> None:
    """The paid share leaves no deductible part of the stated hours."""
    event = _interruption(date(2024, 12, 10))
    ccnl = load_ccnl("tessile-smi")
    within_their_clause(
        (event,), ccnl, WorkerCategory.OPERAIO, frozenset({"intermedio"})
    )
    rate = Decimal("1798.45") / Decimal(176)
    settled = unpaid_part(event, HourlyTerms(ccnl=ccnl), rate)
    assert settled.hourly_rate == Decimal(0)
    assert Decimal("1798.45") - settled.hours * settled.hourly_rate == Decimal(
        "1798.45"
    )


def test_other_worker_cannot_claim_intermediate_interruption() -> None:
    """A different role does not acquire the intermediary pay protection."""
    with pytest.raises(InvalidInputError, match="for roles intermedio alone"):
        within_their_clause(
            (_interruption(date(2024, 12, 10)),),
            load_ccnl("tessile-smi"),
            WorkerCategory.OPERAIO,
            frozenset(),
        )


def test_superseded_intermediate_clause_cannot_be_used_in_2025() -> None:
    """The renewal ends this particular historical clause on 1 January."""
    with pytest.raises(InvalidInputError, match="ended before 2025-01-01"):
        within_their_clause(
            (_interruption(date(2025, 1, 10)),),
            load_ccnl("tessile-smi"),
            WorkerCategory.OPERAIO,
            frozenset({"intermedio"}),
        )
