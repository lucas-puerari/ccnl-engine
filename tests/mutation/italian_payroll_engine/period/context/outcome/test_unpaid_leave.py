"""Which months without work suspend Fondo Est: the kind of leave decides.

Regulation of the fund, art. 3 ("aspettativa non retribuita"), circular 2/2010
(the parental leave and the unpaid leave for sickness are such) and FAQ (the
compulsory maternity leave has the contribution due).  Commercio level 4: 13.00
of the employer and 2.00 of the worker a month; Ortofrutticoli: 10.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast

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
from italian_payroll_engine.absence.inputs import (
    DISCIPLINARY_SUSPENSION,
    IMPUTABLE_ABSENCE,
    UNJUSTIFIED_ABSENCE,
)
from italian_payroll_engine.events import (
    AbsenceEvent,
    BonusEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    SicknessEpisode,
    WorkEvent,
)
from italian_payroll_engine.fund.health.default.policies import IDLE_SHARE
from italian_payroll_engine.fund.health.suspension.rules import SUSPENDED
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.outcome.rules import _leave_days

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

_D = Decimal
_HIRED = date(2015, 1, 1)
_JULY = (date(2026, 7, 1), date(2026, 7, 31))


def _run(
    *events: WorkEvent,
    month: int = 7,
    ccnl_id: str = "commercio-confcommercio",
    fixed_term: bool = False,
    funds: frozenset[str] = frozenset({"ebt", "fondo_est"}),
) -> PeriodResult:
    hired = date(2026, 1, 1) if fixed_term else _HIRED
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            facts=PeriodFacts(events=events),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="4",
                contract_type=FixedTerm() if fixed_term else Permanent(),
                employment_period=EmploymentPeriod(
                    hired, date(2026, 12, 31) if fixed_term else None
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                category=WorkerCategory.IMPIEGATO,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                contractual_funds=funds,
            ),
        )
    )


def _shares(result: PeriodResult) -> tuple[Decimal, Decimal, bool]:
    """Read Fondo Est in ``result``.

    Returns:
        The two shares, and whether the notice of the suspension is there.
    """

    def total(account: AccountKind) -> Decimal:
        return sum(
            (
                e.amount
                for e in result.ledger_entries
                if e.account is account and "fondo_est" in e.entry_id
            ),
            _D(0),
        )

    return (
        total(AccountKind.BILATERAL_FUND_EMPLOYER),
        total(AccountKind.BILATERAL_FUND_EMPLOYEE),
        SUSPENDED in {i.code for i in result.issues},
    )


def _absence(
    first: date = _JULY[0],
    last: date = _JULY[1],
    *,
    no_pay_due: bool = True,
    reason: str | None = None,
    rate: str | None = None,
) -> AbsenceEvent:
    return AbsenceEvent(
        first,
        _D(168),
        hourly_rate=None if rate is None else _D(rate),
        end_date=last,
        working_days=None if rate else sum(d.weekday() < 6 for d in _span(first, last)),
        suspends_accrual=True,
        no_pay_due=no_pay_due,
        reason=reason,
    )


def _span(first: date, last: date) -> list[date]:
    return [first.replace(day=d) for d in range(first.day, last.day + 1)]


def _parental(first: date = _JULY[0], last: date = _JULY[1]) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        first, last, child_born_on=date(2020, 1, 1), taken=ParentalLeaveTaken(0, 0, 0)
    )


_SUSPENDED = (_D(0), _D(0), True)
_OWED = (_D("13.00"), _D("2.00"), False)
_NOT_WITHHELD = (_D("13.00"), _D(0), False)


@pytest.mark.parametrize(
    ("events", "month", "expected"),
    [
        ((_absence(),), 7, _SUSPENDED),
        ((_absence(reason=DISCIPLINARY_SUSPENSION),), 7, _NOT_WITHHELD),
        ((_absence(reason=UNJUSTIFIED_ABSENCE),), 7, _NOT_WITHHELD),
        ((_absence(reason=IMPUTABLE_ABSENCE),), 7, _NOT_WITHHELD),
        ((_parental(),), 7, _SUSPENDED),
        ((_parental(date(2026, 6, 15), date(2026, 8, 15)),), 7, _SUSPENDED),
        ((_parental(date(2026, 7, 2)),), 7, _OWED),
        ((_parental(last=date(2026, 7, 30)),), 7, _OWED),
        (
            (
                _parental(date(2026, 2, 1), date(2026, 2, 14)),
                _absence(date(2026, 2, 15), date(2026, 2, 28)),
            ),
            2,
            _SUSPENDED,
        ),
        (
            (_absence(date(2026, 11, 1), date(2026, 11, 30)),),
            11,
            _SUSPENDED,
        ),
        (
            (_absence(date(2026, 8, 3), date(2026, 8, 31)),),
            8,
            _OWED,
        ),
    ],
    ids=[
        "leave",
        "disciplinary suspension",
        "unjustified absence",
        "absence imputable to the worker",
        "parental leave with the INPS indemnity",
        "parental leave of three months",
        "parental leave from the second",
        "parental leave until the thirtieth",
        "parental leave and then a leave, February",
        "a Sunday holiday paid in the leave",
        "one Saturday worked",
    ],
)
def test_the_kind_of_leave_decides(
    events: tuple[WorkEvent, ...], month: int, expected: tuple[Decimal, Decimal, bool]
) -> None:
    """The shares of Fondo Est, and the notice of the suspension."""
    assert _shares(_run(*events, month=month)) == expected


@pytest.mark.parametrize("ebt", [frozenset({"ebt"}), frozenset[str]()])
def test_a_month_without_pay_owes_no_share_and_no_net(ebt: frozenset[str]) -> None:
    """July 2026 without work or pay: the 2.00 of the worker has no pay to leave.

    1,843.66 are deducted whole, whether the employer pays the EBT or omits
    it, and the run closes at zero.
    """
    result = _run(_absence(), funds=ebt | {"fondo_est"})

    assert _shares(result) == _SUSPENDED
    assert result.period_gross == result.unpaid_absence_deduction
    assert result.period_net == _D(0)


def test_a_sickness_suspends_the_fund_past_the_comporto() -> None:
    """Commercio, 180 days in the calendar year: 1 January to 29 June.

    May is paid, June pays its first 29 days, July is wholly past the comporto.
    """
    sick = SicknessEpisode("s", date(2026, 1, 1), date(2026, 7, 31))
    assert _shares(_run(sick, month=5)) == _OWED
    assert _shares(_run(sick, month=6)) == _OWED
    assert _shares(_run(sick)) == _SUSPENDED


def test_a_relapse_of_the_same_run_continues_its_episode() -> None:
    """Two episodes past the comporto in one month: the second is a relapse.

    Sick from 1 January to 14 August and again from the 15th: the relapse adds to
    the 180 days, so August is past them as with a single episode.
    """
    first = SicknessEpisode("s", date(2026, 1, 1), date(2026, 8, 14))
    again = SicknessEpisode("r", date(2026, 8, 15), date(2026, 8, 31), relapse_of="s")
    assert _shares(_run(first, again, month=8)) == _SUSPENDED
    assert _shares(_run(again, first, month=8)) == _SUSPENDED


def test_a_sickness_unpaid_within_the_comporto_leaves_the_fund_due() -> None:
    """Ortofrutticoli, fixed term: INPS pays the days worked before, 30 here.

    The days after them have no pay but the place is kept: no unpaid leave, so
    the employer owes 10.00.
    """
    sick = SicknessEpisode(
        "s", date(2026, 5, 1), date(2026, 7, 31), prior_worked_days=30
    )
    result = _run(sick, ccnl_id="ortofrutticoli-agrumari", fixed_term=True)
    assert result.period_net == 0
    assert _shares(result) == (_D("10.00"), _D(0), False)


def test_a_strike_of_the_whole_month_leaves_the_fund_due() -> None:
    """A strike has no pay either, and the month counts for the worker."""
    strike = _absence(no_pay_due=False)
    employer, _, suspended = _shares(_run(strike))
    assert (employer, suspended) == (_D("13.00"), False)


def test_a_suspended_fund_is_not_named_as_not_withheld() -> None:
    """The notice of the share not withheld names the other funds alone."""
    named = [i.message for i in _run(_absence()).issues if i.code == IDLE_SHARE]
    assert len(named) == 1
    assert "ebt" in named[0]
    assert "fondo_est" not in named[0]


def test_a_leave_of_another_month_holds_no_day_of_this_one() -> None:
    """The parental leave of July holds no day of September, a bonus none ever."""
    september = (date(2026, 9, 1), date(2026, 9, 30))
    terms = cast("SicknessTerms", None)
    assert _leave_days(_parental(), september, terms) == frozenset()
    assert _leave_days(BonusEvent(_JULY[0], _D(100)), _JULY, terms) == frozenset()
