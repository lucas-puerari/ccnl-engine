"""The contractual funds of a month whose events leave no pay.

The payslip is at zero.  Fondo Est and FONTUR suspend the contribution in an
unpaid leave, so neither the 13.00 of Commercio, nor the 12.00 of Pubblici
esercizi, nor the 10.00 of the Terme is owed; FAST (Turismo), not read as
suspended, is owed by the employer (10.00).  No share of the worker is withheld,
which a notice says.  No share in percent and no elemento distinto
is due.
"""

from __future__ import annotations

from calendar import monthrange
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
from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.events import (
    AbsenceEvent,
    FringeEvent,
    SicknessEpisode,
    WorkEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.fund.health.default import IDLE_SHARE
from italian_payroll_engine.fund.health.suspension.rules import SUSPENDED
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind

_D = Decimal
_HIRED = date(2015, 1, 1)
_COMMERCIO, _FIPE = "commercio-confcommercio", "pubblici-esercizi-fipe-angem"
_TERMALI, _TURISMO = "aziende-termali-federterme", "turismo-federalberghi"
_ANIP = "multiservizi-anip"
_FUNDS = frozenset({"ebt", "fondo_est"})
_LEVELS = {
    _COMMERCIO: ("4", WorkerCategory.IMPIEGATO),
    _FIPE: ("4", WorkerCategory.OPERAIO),
    _TERMALI: ("6", WorkerCategory.OPERAIO),
    _TURISMO: ("4", WorkerCategory.OPERAIO),
    _ANIP: ("2", WorkerCategory.OPERAIO),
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
        (_COMMERCIO, _FUNDS, "0"),
        (_COMMERCIO, frozenset(), "0"),
        (_FIPE, _FUNDS | {"covelco"}, "0"),
        (_FIPE, frozenset(), "0"),
        (_TERMALI, None, "0"),
        (_TERMALI, frozenset({"fontur_terme"}), "0"),
        (_TERMALI, frozenset(), "0"),
        (_TURISMO, frozenset({"fast"}), "10.00"),
    ],
)
def test_an_unpaid_month_is_a_payslip_at_zero(
    ccnl_id: str, funds: frozenset[str] | None, employer: str
) -> None:
    """The employer's share of FAST alone, with or without the funds."""
    result = _run(ccnl_id, funds, _off())
    assert result.period_net == 0
    assert result.period_gross == result.unpaid_absence_deduction
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYER) == _D(employer)
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == 0
    codes = {i.code for i in result.issues}
    assert IDLE_SHARE in codes
    assert (SUSPENDED in codes) is (ccnl_id != _TURISMO)


def test_a_sickness_past_the_paid_days_is_a_payslip_at_zero() -> None:
    """Commercio, sick since September 2025: July 2026 has no pay left."""
    sick = SicknessEpisode("s", date(2025, 9, 1), date(2026, 7, 31))
    result = _run(_COMMERCIO, _FUNDS, sick)
    assert result.period_net == 0
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == 0
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYER) == 0


@pytest.mark.parametrize(
    ("ccnl_id", "funds", "employer"),
    [(_TERMALI, None, "0"), (_ANIP, frozenset({"onbsi", "asim"}), "6.50")],
    ids=["terme", "multiservizi"],
)
def test_an_injury_inail_pays_whole_is_a_payslip_at_zero(
    ccnl_id: str, funds: frozenset[str] | None, employer: str
) -> None:
    """Hurt on 9 January 2026: in July INAIL covers the net pay by itself.

    Multiservizi: ASIM 6.00 and ONBSI 0.50 of the employer.  Neither text
    suspends the fund in an injury.
    """
    injury = WorkInjuryEvent(date(2026, 1, 9), date(2026, 12, 31))
    result = _run(ccnl_id, funds, injury)
    assert result.period_net == 0
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == 0
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYER) == _D(employer)
    codes = {i.code for i in result.issues}
    assert IDLE_SHARE in codes
    assert SUSPENDED not in codes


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
    ("events", "month"),
    [((), 7), ((_off(2),), 7)],
    ids=["no absence", "one day worked"],
)
def test_a_month_with_pay_withholds_the_share(
    events: tuple[WorkEvent, ...], month: int
) -> None:
    """Commercio: 2.00 of Fondo Est, and the EBT on the minimo."""
    result = _run(_COMMERCIO, _FUNDS, *events, month=month)
    assert _sum(result, AccountKind.BILATERAL_FUND_EMPLOYEE) > _D("2.00")
    assert not {IDLE_SHARE, SUSPENDED} & {i.code for i in result.issues}
