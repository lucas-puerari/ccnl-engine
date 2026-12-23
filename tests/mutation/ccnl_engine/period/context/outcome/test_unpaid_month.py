"""The contractual funds of a month whose events leave no pay.

The payslip is at zero.  Fondo Est suspends the contribution in an unpaid
leave, so neither the 13.00 of Commercio nor the 12.00 of Pubblici esercizi is
owed; FONTUR is owed by the employer (10.00) and the worker's share is not
withheld, which a notice says.  No share in percent and no elemento distinto
is due.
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
from ccnl_engine.errors import OutOfScopeError
from ccnl_engine.events import (
    AbsenceEvent,
    FringeEvent,
    SicknessEpisode,
    WorkEvent,
)
from ccnl_engine.fund.health.default import IDLE_SHARE
from ccnl_engine.fund.health.suspension.rules import SUSPENDED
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
    ccnl_id: str,
    funds: frozenset[str] | None,
    *events: WorkEvent,
    month: int = 7,
    week: int | None = None,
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
                full_time_week_days=week,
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
        (_COMMERCIO, _FUNDS, "0"),
        (_COMMERCIO, frozenset(), "0"),
        (_FIPE, _FUNDS | {"covelco"}, "0"),
        (_FIPE, frozenset(), "0"),
        (_TERMALI, None, "0"),
        (_TERMALI, frozenset({"fontur_terme"}), "10.00"),
        (_TERMALI, frozenset(), "0"),
    ],
)
def test_an_unpaid_month_is_a_payslip_at_zero(
    ccnl_id: str, funds: frozenset[str] | None, employer: str
) -> None:
    """The employer's share of FONTUR alone, with or without the funds."""
    result = _run(ccnl_id, funds, _off())
    assert result.period_net == 0
    assert result.period_gross == result.unpaid_absence_deduction
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYER) == _D(employer)
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == 0
    codes = {i.code for i in result.issues}
    assert IDLE_SHARE in codes
    assert (SUSPENDED in codes) is (ccnl_id != _TERMALI)


def test_a_sickness_past_the_paid_days_is_a_payslip_at_zero() -> None:
    """Commercio, sick since September 2025: July 2026 has no pay left."""
    sick = SicknessEpisode("s", date(2025, 9, 1), date(2026, 7, 31))
    result = _run(_COMMERCIO, _FUNDS, sick)
    assert result.period_net == 0
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == 0
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYER) == 0


def test_the_contributions_on_a_benefit_in_kind_stay_owed() -> None:
    """Commercio, a car worth 1,500 in a month without pay.

    INPS of the worker on it: 9.19%, 0.30% for the CIGS and a third of the
    0.80% of the FIS, 9.7567% of 1,500.00 = 146.35, which no pay covers: the
    run stops and says so.
    """
    car = FringeEvent(date(2026, 7, 10), _D(1500))
    with pytest.raises(OutOfScopeError) as error:
        _run(_COMMERCIO, _FUNDS, _off(), car)
    assert (
        "the net pay of the run is -146.35 after unpaid absences of 1843.66: the "
        "deductions other than IRPEF and surtax (employee contributions 146.35, "
        "those due on the benefits in kind of 1500 included) exceed the pay of "
        "the run; the worker still owes 146.35, and carrying it to a later "
        "payslip is not modelled"
    ) in str(error.value)
    assert error.value.reason == "negative_net"


def test_a_holiday_paid_in_the_leave_has_its_ebt() -> None:
    """Commercio, November off: Sunday 1 is paid apart.

    0.05% of the 1,816.68 of paga base and contingenza is 0.91, withheld from
    the pay of the holiday.
    """
    result = _run(_COMMERCIO, _FUNDS, _off(month=11), month=11)
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == _D("0.91")
    assert result.period_net > 0
    assert IDLE_SHARE not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("ccnl_id", "events"),
    [(_COMMERCIO, ()), (_FIPE, (_off(2),))],
    ids=["no absence", "one day worked"],
)
def test_a_month_with_pay_withholds_the_share(
    ccnl_id: str, events: tuple[WorkEvent, ...]
) -> None:
    """2.00 of Fondo Est, and the EBT on the minimo."""
    result = _run(ccnl_id, _FUNDS, *events)
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYEE) > _D("2.00")
    assert not {IDLE_SHARE, SUSPENDED} & {i.code for i in result.issues}


@pytest.mark.parametrize("week", [None, 5, 6])
def test_a_day_worked_without_pay_keeps_fondo_est_due(week: int | None) -> None:
    """Commercio, 1 July worked and 26 days off: 26/26, nothing is left to pay.

    The month is not wholly in the leave: the employer owes its 13.00, and the
    2.00 of the worker are not withheld from a payslip at zero.
    """
    result = _run(_COMMERCIO, _FUNDS, _off(2), week=week)
    assert result.period_net == 0
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYER) == _D("13.00")
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == 0
    codes = {i.code for i in result.issues}
    assert IDLE_SHARE in codes
    assert SUSPENDED not in codes
