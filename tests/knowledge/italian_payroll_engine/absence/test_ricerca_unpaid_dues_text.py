"""Research payroll: 2024 art. 142 p. 168 and 2002 arts. 12, 18 bis, 44.

The 2025-2027 C3 table p. 27 gives level VI EUR 2,170.13 a month.
A complete month of approved unpaid leave takes off EUR 2,170.13.
A delegated union share of EUR 17 is withheld from the net, not the gross.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import FixedTerm, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("enti-ricerca-aran")


def _run(
    *events: AbsenceEvent,
    fixed: bool = False,
    dues: bool = False,
) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id="enti-ricerca-aran",
        level_code="VI",
        category=WorkerCategory.IMPIEGATO,
        contract_type=(
            FixedTerm(term_ends_on=date(2026, 12, 31)) if fixed else Permanent()
        ),
        union_dues_from=date(2026, 3, 1) if dues else None,
        union_dues_amount=Decimal(17) if dues else None,
    )


@pytest.mark.parametrize(
    "reason",
    ["family_recovery", "personal_family"],
)
def test_approved_unpaid_leave_suspends_monthly_pay(reason: str) -> None:
    """2002 art. 18 bis c. 2 p. 76 and art. 12 c. 1 p. 70: no wages.

    Family recovery lasts for the approved project; personal leave can last
    twelve months in three years, at most two periods. March is one such month.
    """
    leave = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(160),
        end_date=date(2026, 3, 31),
        no_pay_due=True,
        suspends_accrual=True,
        reason=reason,
    )
    result = _run(leave)
    assert result.period_gross == Decimal("2170.13")
    assert result.unpaid_absence_deduction == Decimal("2170.13")
    assert result.paid_gross == Decimal(0)


def test_fixed_term_unpaid_permission_uses_signed_fifteen_day_limit() -> None:
    """2024 art. 142 c. 1(d) p. 168: 15 days, not the census's ten.

    For a 30-day daily quota, 2,170.13 / 30 x 15 = 1,085.065,
    rounded to EUR 1,085.07.
    """
    leave = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(80),
        hourly_rate=Decimal("13.5633125"),
        end_date=date(2026, 3, 15),
        working_days=15,
        no_pay_due=True,
        suspends_accrual=True,
        reason="fixed_term_permission",
    )
    result = _run(leave, fixed=True)
    assert result.unpaid_absence_deduction == Decimal("1085.07")


def test_written_union_delegation_withholds_the_individually_set_share() -> None:
    """2002 art. 44 cc. 1-4 p. 25: delegated monthly share, from next month.

    A written delegation dated February sets EUR 17, an employer-known amount;
    it leaves the EUR 2,170.13 contractual gross unchanged.
    """
    result = _run(dues=True)
    assert result.period_gross == Decimal("2170.13")
    assert sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.source_item_id.startswith("union_dues_")
        ),
        Decimal(0),
    ) == Decimal(17)
