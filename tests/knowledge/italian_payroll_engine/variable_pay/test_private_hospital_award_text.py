"""Private hospital incentive and separate local results bonus, Arts. 7, 65 and 73."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import (
    AnnualAttendance,
    EmploymentPeriod,
    PriorYearTaxFacts,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_CCNL = "sanita-privata-aiop-aris"
pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


def _base(result: PeriodResult) -> object:
    """Read the accrued TFR decision.

    Returns:
        The current month's TFR base.
    """
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return decision.inputs["base"]


@pytest.mark.parametrize(
    ("worked", "protected", "award"),
    [
        (258, 0, 450),
        (257, 0, 435),
        (267, 0, 585),
        (270, 0, 585),
        (227, 0, 0),
        (257, 1, 450),
    ],
    ids=["target", "one-missed", "upper", "above-upper", "floor", "one-protected"],
)
def test_the_july_award_uses_the_previous_july_to_june(
    worked: int, protected: int, award: int
) -> None:
    """Art. 65 pp. 95-96: 450 + 15 x (eligible days - 258), bounded at 0 and 585."""
    facts = PeriodFacts(
        annual_attendance=AnnualAttendance(worked_days=worked, protected_days=protected)
    )
    result = commercio_run(ccnl_id=_CCNL, level_code="D", month=7, facts=facts)
    expected = Decimal("1953.87") + award
    assert result.period_gross == expected
    assert _base(result) == expected  # Art. 73 p. 99 lists the incentive.
    assert "annual_attendance_unknown" not in {i.code for i in result.issues}
    assert not any(
        e.account is AccountKind.SUBSTITUTE_TAX for e in result.ledger_entries
    )


def test_attendance_is_requested_in_july_but_not_in_june() -> None:
    """July's due award cannot be computed without certified counts."""
    july = commercio_run(ccnl_id=_CCNL, level_code="D", month=7)
    june = commercio_run(ccnl_id=_CCNL, level_code="D", month=6)
    assert "annual_attendance_unknown" in {i.code for i in july.issues}
    assert "annual_attendance_unknown" not in {i.code for i in june.issues}
    assert june.period_gross == Decimal("1953.87")


def _last_pay(ended: date, days: int | None) -> PeriodResult:
    """Run the last month of a level D worker hired in 2020.

    Returns:
        The result with the stated days of presence.
    """
    facts = (
        None
        if days is None
        else PeriodFacts(
            annual_attendance=AnnualAttendance(worked_days=days, protected_days=0)
        )
    )
    return commercio_run(
        ccnl_id=_CCNL,
        level_code="D",
        month=ended.month,
        facts=facts,
        employment_period=EmploymentPeriod(date(2020, 1, 1), ended),
    )


@pytest.mark.parametrize(
    ("ended", "days", "award"),
    [
        (date(2026, 6, 30), 258, 450),
        (date(2026, 6, 30), 257, 435),
        (date(2026, 6, 30), 267, 585),
        (date(2026, 6, 30), 228, 0),
        (date(2026, 4, 30), 238, 150),
        (date(2026, 7, 10), 258, 450),
    ],
    ids=["target", "one-missed", "upper", "floor", "end-of-april", "july"],
)
def test_a_leaver_takes_the_award_with_the_last_pay(
    ended: date, days: int, award: int
) -> None:
    """Art. 65 p. 95: "A tutto il personale compete un premio".

    Until 30 April with 238 days: 450 - 15 x 20 = 150, without twelfths.  The
    award is in the gross and, as Art. 73 p. 99 names it, in the TFR base.
    """
    without, paid = _last_pay(ended, 0), _last_pay(ended, days)
    assert paid.period_gross - without.period_gross == Decimal(award)
    assert Decimal(str(_base(paid))) - Decimal(str(_base(without))) == Decimal(award)


@pytest.mark.parametrize(
    "ended", [date(2026, 6, 30), date(2026, 7, 10)], ids=["june", "july"]
)
def test_a_leaver_without_stated_days_gets_a_notice(ended: date) -> None:
    """The pay stays the same as with no day of presence and is not blocked."""
    result = _last_pay(ended, None)
    (notice,) = (i for i in result.issues if i.fact == "annual_attendance")
    assert notice.code == "attendance_award_at_exit_unstated"
    assert not notice.blocks
    assert result.period_gross == _last_pay(ended, 0).period_gross


@pytest.mark.parametrize("included", [True, False], ids=["included", "excluded"])
def test_a_declared_local_award_uses_its_own_tax_and_tfr_terms(included: bool) -> None:
    """Art. 7 p. 8 leaves the award to the local parties: example EUR 500.

    Add EUR 48.78 INPS employee contributions at 9.7567% and EUR 4.51
    substitute tax (1% of 500 - 48.78), not an Art. 65 payment.
    """
    event = BonusEvent(
        date(2026, 3, 10),
        Decimal(500),
        kind="productivity_bonus",
        tfr_relevant=included,
    )
    prior = PriorYearTaxFacts(employment_income=Decimal(24000))
    paid = regular_period(
        ccnl_id=_CCNL, level_code="D", month=3, prior_year=prior, events=(event,)
    )
    plain = regular_period(ccnl_id=_CCNL, level_code="D", month=3, prior_year=prior)
    assert paid.period_gross - plain.period_gross == Decimal(500)
    assert _base(paid) == Decimal("2453.87" if included else "1953.87")
    silent = regular_period(
        ccnl_id=_CCNL,
        level_code="D",
        month=3,
        prior_year=prior,
        events=(replace(event, tfr_relevant=None),),
    )
    assert _base(silent) == Decimal("1953.87")  # Art. 73 names Art. 65 only.
    sub = [
        e.amount for e in paid.ledger_entries if e.account is AccountKind.SUBSTITUTE_TAX
    ]
    assert sub == [Decimal("4.51")]
    assert paid.period_net - plain.period_net == Decimal("446.71")
