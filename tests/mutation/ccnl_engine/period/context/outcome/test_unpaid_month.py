"""The contractual funds of a month whose events leave no pay.

The payslip is at zero: the employer owes the fixed shares (Fondo Est 13.00
in Commercio, 12.00 in Pubblici esercizi, 10% of solidarity on them), no
share in percent and no elemento distinto is due, and the worker's share is
not withheld, which a notice says.
"""

from __future__ import annotations

from calendar import monthrange
from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from ccnl_engine.events import AbsenceEvent, SicknessEpisode, WorkEvent
from ccnl_engine.fund.health.default import IDLE_SHARE
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from ccnl_engine.ledger.models import AccountKind

_D = Decimal
_HIRED = date(2015, 1, 1)
_COMMERCIO, _FIPE = "commercio-confcommercio", "pubblici-esercizi-fipe-angem"
_TERMALI = "aziende-termali-federterme"
_FUNDS = frozenset({"ebt", "fondo_est"})
_LEVELS = {
    _COMMERCIO: ("4", WorkerCategory.IMPIEGATO),
    _FIPE: ("4", WorkerCategory.OPERAIO),
    _TERMALI: ("6", WorkerCategory.OPERAIO),
}


def _off(first: int = 1, month: int = 7) -> AbsenceEvent:
    days = [date(2026, month, d) for d in range(first, monthrange(2026, month)[1] + 1)]
    return AbsenceEvent(
        days[0],
        _D(8),
        end_date=days[-1],
        working_days=sum(d.weekday() < 6 for d in days),
        suspends_accrual=True,
        no_pay_due=True,
    )


def _run(
    ccnl_id: str, funds: frozenset[str] | None, *events: WorkEvent, month: int = 7
) -> PeriodResult:
    level, category = _LEVELS[ccnl_id]
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            facts=PeriodFacts(events=events),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                category=category,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20), contractual_funds=funds),
        )
    )


def _sum(result: PeriodResult, account: AccountKind) -> Decimal:
    entries = (e.amount for e in result.ledger_entries if e.account is account)
    return sum(entries, _D(0))


@pytest.mark.parametrize(
    ("ccnl_id", "funds", "employer"),
    [
        (_COMMERCIO, _FUNDS, "13.00"),
        (_COMMERCIO, frozenset(), "0"),
        (_FIPE, _FUNDS | {"covelco"}, "12.00"),
        (_FIPE, frozenset(), "0"),
        (_TERMALI, None, "0"),
        (_TERMALI, frozenset({"fontur_terme"}), "10.00"),
        (_TERMALI, frozenset(), "0"),
    ],
)
def test_an_unpaid_month_is_a_payslip_at_zero(
    ccnl_id: str, funds: frozenset[str] | None, employer: str
) -> None:
    """The employer's fixed share alone, with or without the funds."""
    result = _run(ccnl_id, funds, _off())
    assert result.period_net == 0
    assert result.period_gross == result.unpaid_absence_deduction
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYER) == _D(employer)
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == 0
    assert IDLE_SHARE in {i.code for i in result.issues}


def test_a_sickness_past_the_paid_days_is_a_payslip_at_zero() -> None:
    """Commercio, sick since September 2025: July 2026 has no pay left."""
    sick = SicknessEpisode("s", date(2025, 9, 1), date(2026, 7, 31))
    result = _run(_COMMERCIO, _FUNDS, sick)
    assert result.period_net == 0
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == 0


@pytest.mark.parametrize(
    ("events", "month"),
    [((), 7), ((_off(2),), 7), ((_off(month=11),), 11)],
    ids=["no absence", "one day worked", "Sunday 1 November paid"],
)
def test_a_month_with_pay_withholds_the_share(
    events: tuple[WorkEvent, ...], month: int
) -> None:
    """Commercio: 2.00 of Fondo Est, and the EBT on the minimo."""
    result = _run(_COMMERCIO, _FUNDS, *events, month=month)
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYEE) > _D("2.00")
    assert IDLE_SHARE not in {i.code for i in result.issues}
