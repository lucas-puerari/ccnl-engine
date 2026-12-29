"""Edilizia: ferie and permits left of the impiegati of the three other CCNLs.

Level 6 on 31 May 2026, hired on 1 January, nothing taken: 8.33 days of ferie
and 36.67 hours of permits.  The day is 8 of the 173 hours in the first two.

- Artigianato, text of 20 May 2025, arts. 47 B, 48, 62 and 70 (PDF pp. 84-85, 91
  and 96): 1,975.08 + 529.12 + 10.33 = 2,514.53.  Ferie 2,514.53 x 8 / 173 x 8.33
  = 968.99, permits 2,514.53 / 173 x 36.67 = 532.94, both out of the TFR, whose
  pay art. 70 lists "esclusivamente".
- CONFAPI ANIEM, text of 15 April 2025, arts. 44 B, 45, 62 and 72 (PDF pp. 85-86,
  94 and 100-101): 1,958.36 + 530.79 + 10.33 = 2,499.48, ferie 963.19 and permits
  529.75.  Art. 72 dates its list 1982-1983 without "esclusivamente": the law
  keeps them in the TFR, a declared reading.  A twelfth of ferie for each month
  "compiuto", no rule for a fraction.
- Cooperative: art. 85 of the renewal of 24 June 2008 (PDF p. 45), arts. 36 and 79
  of the text of 2000 (PDF pp. 47 and 87): 2,043.34 + 530.98 + 10.33 = 2,584.65.
  A day of ferie is "un venticinquesimo": 861.55; permits 547.81, by the
  twelfths of art. 85.  Art. 36 lists the pay of the TFR "esclusivamente".

The hours of a year not taken by 30 June are paid in June by the first two; the
text of the cooperative has no deadline.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

_ENGINE = PayrollEngine.bundled()
_CNA, _ANIEM = "edilizia-artigianato-cna", "edilizia-pmi-confapi-aniem"
_COOP = "edilizia-cooperative-ancpl"
_CLERK = WorkerCategory.IMPIEGATO
_HIRED, _END = date(2026, 1, 1), date(2026, 5, 31)
_DEADLINE = [_CNA, _ANIEM]


def _run(
    ccnl_id: str,
    month: int,
    *,
    period: EmploymentPeriod,
    left: tuple[LeaveBalance, ...] = (),
    category: WorkerCategory = _CLERK,
    level: str = "6",
    days: int = 5,
) -> PeriodResult:
    hours = ContributableHours(Decimal(160))
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=category,
                contract_type=Permanent(),
                employment_period=period,
                seniority=SeniorityFact.since(
                    period.started_on, SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
                full_time_week_days=days,
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(
                ordinary_hours_worked=None if category is _CLERK else hours
            ),
            opening_state=(
                fresh_tax_year(2026, leave_balances=left)
                if left
                else PeriodState.zero()
            ),
        )
    )


def _balance(ferie: int, permits: int) -> tuple[LeaveBalance, ...]:
    """Return the leave of January to April, none taken, in twelfths.

    Returns:
        Four times the yearly days and hours.
    """
    return (
        LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(4 * ferie), Decimal(0)),
        LeaveBalance(LeaveBucket.ROL, 2026, Decimal(4 * permits), Decimal(0)),
    )


def _paid(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.split("_")[1]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("leave_")
    }


def _tfr(result: PeriodResult) -> Decimal:
    entries = result.ledger_entries
    return sum((e.amount for e in entries if e.account == "tfr_accrual"), Decimal(0))


@pytest.mark.parametrize(
    ("ccnl_id", "days", "yearly", "ferie", "permits"),
    [
        pytest.param(_CNA, 5, 20, "968.99", "532.94", id="cna-five-days"),
        pytest.param(_CNA, 6, 24, "968.99", "532.94", id="cna-six-days"),
        pytest.param(_ANIEM, 5, 20, "963.19", "529.75", id="aniem-five-days"),
        pytest.param(_ANIEM, 6, 24, "963.19", "529.75", id="aniem-six-days"),
        pytest.param(_COOP, 5, 20, "861.55", "547.81", id="coop-five-days"),
        pytest.param(_COOP, 6, 20, "861.55", "547.81", id="coop-six-days"),
    ],
)
@pytest.mark.census("edilizia-artigianato-cna")
@pytest.mark.census("edilizia-pmi-confapi-aniem")
@pytest.mark.census("edilizia-cooperative-ancpl")
def test_what_is_left_at_the_end(
    ccnl_id: str, days: int, yearly: int, ferie: str, permits: str
) -> None:
    """Five twelfths of the ferie and of the 88 hours."""
    period = EmploymentPeriod(_HIRED, _END)
    result = _run(ccnl_id, 5, period=period, left=_balance(yearly, 88), days=days)

    assert _paid(result) == {"ferie": Decimal(ferie), "rol": Decimal(permits)}


@pytest.mark.parametrize(
    ("ccnl_id", "change"),
    [
        pytest.param(_CNA, "-6.01", id="cna"),
        pytest.param(_ANIEM, "-5.97", id="aniem"),
        pytest.param(_COOP, "-5.64", id="coop"),
    ],
)
@pytest.mark.census("edilizia-artigianato-cna")
@pytest.mark.census("edilizia-pmi-confapi-aniem")
@pytest.mark.census("edilizia-cooperative-ancpl")
def test_the_tfr_of_what_is_left(ccnl_id: str, change: str) -> None:
    """Four of the five twelfths, in no closed list of the TFR: the 0.50% alone.

    Artigianato 1,201.54 x 0.50% = 6.01, cooperative 1,127.49 x 0.50% = 5.64;
    ANIEM 1,194.35 x 0.50% = 5.97.
    """
    period = EmploymentPeriod(_HIRED, _END)
    none = _run(ccnl_id, 5, period=period, left=_balance(0, 0))
    left = _run(ccnl_id, 5, period=period, left=_balance(20, 88))

    assert _tfr(left) - _tfr(none) == Decimal(change)


@pytest.mark.parametrize(
    ("ccnl_id", "days", "hours"),
    [
        pytest.param(_CNA, 20, "3.78", id="cna"),
        pytest.param(_ANIEM, 0, "3.78", id="aniem"),
        pytest.param(_COOP, 20, "7.33", id="coop"),
    ],
)
@pytest.mark.census("edilizia-artigianato-cna")
@pytest.mark.census("edilizia-pmi-confapi-aniem")
@pytest.mark.census("edilizia-cooperative-ancpl")
def test_the_month_of_the_hire(ccnl_id: str, days: int, hours: str) -> None:
    """Hired on 16 May, 16 days: a twelfth but for ANIEM; the hours by the day."""
    result = _run(ccnl_id, 5, period=EmploymentPeriod(date(2026, 5, 16), None))
    accrued = {b.bucket: b.accrued for b in result.leave_balances}

    assert accrued[LeaveBucket.FERIE] == Decimal(days) / 12
    assert round(accrued[LeaveBucket.ROL], 2) == Decimal(hours)


@pytest.mark.parametrize("ccnl_id", _DEADLINE)
@pytest.mark.census("edilizia-artigianato-cna")
@pytest.mark.census("edilizia-pmi-confapi-aniem")
def test_the_permits_of_the_year_before_are_paid_in_june(ccnl_id: str) -> None:
    """Ten hours of 2025: nothing in May, a hundred and seventy-third each in June."""
    period = EmploymentPeriod(date(2025, 1, 1), None)
    left = (LeaveBalance(LeaveBucket.ROL, 2025, Decimal(120), Decimal(0)),)
    paid = {_CNA: "145.35", _ANIEM: "144.48"}[ccnl_id]

    assert _paid(_run(ccnl_id, 5, period=period, left=left)) == {}
    assert _paid(_run(ccnl_id, 6, period=period, left=left)) == {"rol": Decimal(paid)}


@pytest.mark.parametrize("ccnl_id", _DEADLINE)
@pytest.mark.census("edilizia-artigianato-cna")
@pytest.mark.census("edilizia-pmi-confapi-aniem")
def test_november_pays_the_fourth(ccnl_id: str) -> None:
    """A twenty-fifth for 4 November: 2,514.53 / 25 and 2,499.48 / 25."""
    period = EmploymentPeriod(date(2025, 1, 1), None)
    items = _run(ccnl_id, 11, period=period).pay_items
    quota = [i.amount for i in items if i.item_id.startswith("ex_november_fourth_")]

    assert quota == [Decimal({_CNA: "100.58", _ANIEM: "99.98"}[ccnl_id])]


@pytest.mark.parametrize("ccnl_id", [_CNA, _ANIEM, _COOP])
def test_the_operai_are_paid_by_the_cassa(ccnl_id: str) -> None:
    """Ferie and gratifica go to the Cassa Edile, the riposi with each hour."""
    result = _run(
        ccnl_id,
        5,
        period=EmploymentPeriod(_HIRED, _END),
        category=WorkerCategory.OPERAIO,
        level="2",
    )

    assert _paid(result) == {}
