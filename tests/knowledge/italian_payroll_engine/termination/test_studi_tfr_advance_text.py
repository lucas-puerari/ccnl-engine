"""Studi professionali: the advance on the TFR, art. 150 (PDF p. 131).

"I lavoratori con anzianità di servizio di almeno 8 (otto) anni possono
chiedere al datore di lavoro una anticipazione non superiore al 70%", for the
health expenses, the first home, the optional leave for maternity and the
training leave, "una sola volta nel corso del rapporto".  The studio withholds
tax: the run that pays the advance taxes it apart, and the end of the employment
settles that tax with the one of the whole (art. 2120 c. 9 c.c., art. 19 c. 4 TUIR).

Level 3 hired in January 2016 who leaves on 31 January 2026: 1,772.37 with three
scatti, a twelfth of the 13th and seven of the 14th, so 2,953.95 / 13.5 = 218.81,
less 0.50% of 3,136.00 = 203.13.  Of the 15,000.00 accrued 7,000.00 were paid in
advance: 8,000.00 are left, 1,000.00 of them revaluations, and grow by 29.04
less 17%, 24.10.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    BonusEvent,
    TerminationTFREvent,
    TfrAdvanceEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    TfrFundBalance,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")

_HIRED, _END = date(2016, 1, 1), date(2026, 1, 31)


def _january(event: WorkEvent, fund: TfrFundBalance) -> PeriodResult:
    return commercio_run(
        event,
        month=1,
        ccnl_id="studi-professionali-confprofessioni",
        level_code="3",
        employment_period=EmploymentPeriod(
            _HIRED, _END, TerminationCause.RESIGNATION, just_cause=False
        ),
        tfr_fund=fund,
    )


def _posted(result: PeriodResult, account: AccountKind) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account is account),
        start=Decimal(0),
    )


@pytest.mark.parametrize(
    ("paid", "taxable", "withheld", "tax"),
    [("7000", "6400", "1472", "1595.20"), ("0", "0", "0", "1587.77")],
    ids=["seventy-per-cent", "none"],
)
def test_the_advance_comes_off_the_tfr(
    paid: str, taxable: str, withheld: str, tax: str
) -> None:
    """8,000.00 + 203.13 + 24.10 are paid; the tax is of the whole TFR.

    7,203.13 and the 6,400.00 of the advance over 121 months, times 12, are
    16,188.85 a year at 23%: 3,128.72, less 61.52 of D.M. 20 March 2008 and the
    1,472.00 withheld on the advance.  Without one: 1,656.72 less 68.95.
    """
    fund = TfrFundBalance(
        2025,
        Decimal(8000),
        revaluations=Decimal(1000),
        advances=Decimal(paid),
        advances_taxable=Decimal(taxable),
        advances_tax=Decimal(withheld),
    )

    result = _january(TerminationTFREvent(_END), fund)

    assert _posted(result, AccountKind.TFR_SETTLEMENT) == Decimal("8227.23")
    assert _posted(result, AccountKind.SEPARATE_TAX) == Decimal(tax)


def test_the_advance_is_not_paid_in_the_run() -> None:
    """One paid before and stated in the fund is not paid again by a run."""
    fund = TfrFundBalance(
        2025, Decimal(8000), revaluations=Decimal(1000), advances=Decimal(7000)
    )
    result = _january(BonusEvent(date(2026, 1, 20), Decimal(10)), fund)

    assert _posted(result, AccountKind.TFR_SETTLEMENT) == 0


def test_the_advance_paid_in_the_run() -> None:
    """7,000.00 of 15,203.13 hold 460.43 of revaluations: 6,539.57 at 23%.

    14,203.13 over 121 months, times 12, are 16,902.90 a year, in the first bracket.
    """
    fund = TfrFundBalance(
        2025, Decimal(15000), revaluations=Decimal(1000), advances=Decimal(0)
    )
    result = _january(TfrAdvanceEvent(date(2026, 1, 20), Decimal(7000)), fund)

    assert _posted(result, AccountKind.TFR_SETTLEMENT) == Decimal(7000)
    assert _posted(result, AccountKind.SEPARATE_TAX) == Decimal("1504.10")
