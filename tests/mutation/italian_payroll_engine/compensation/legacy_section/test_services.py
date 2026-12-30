"""The missing section of the employer when the run divides the month by days."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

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
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisciplinaryFineEvent,
    MaternityLeaveEvent,
    OvertimeEvent,
    PaternityLeaveEvent,
    PollingDutyEvent,
    SicknessEpisode,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue

_D = Decimal
_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_HIRED = date(2015, 1, 1)
_DAY = date(2026, 8, 5)


def _run(
    *events: WorkEvent,
    legacy: bool | None = None,
    ccnl: str = _STAFF,
    promoted: bool = False,
    **facts: Any,  # noqa: ANN401 - fields of Employment
) -> PeriodResult:
    promotion = SeniorityPromotion(date(2026, 8, 17), "4") if promoted else None
    employment: dict[str, Any] = {
        "ccnl_id": ccnl,
        "level_code": "3S" if ccnl == _STAFF else "C3",
        "contract_type": Permanent(),
        "employment_period": EmploymentPeriod(_HIRED, None),
        "seniority": SeniorityFact(
            139, date(2026, 8, 1), SenioritySource.EMPLOYER_RECORDS, promotion=promotion
        ),
        "pension_fund": NoPensionFund(),
        "tfr_treasury_fund": False,
        "roles": frozenset(),
    }
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 8),
            payment_date=date(2026, 8, 27),
            facts=PeriodFacts(events=events),
            employment=Employment(**(employment | facts)),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=legacy
            ),
        )
    )


def _off(first: int, last: int, days: int, rate: str | None = None) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 8, first),
        _D(8 * days),
        end_date=date(2026, 8, last),
        working_days=days,
        suspends_accrual=False,
        no_pay_due=True,
        hourly_rate=None if rate is None else _D(rate),
    )


def _asked(result: PeriodResult) -> list[CalculationIssue]:
    return [
        i
        for i in result.issues
        if i.fact == "legacy_section_applicable" and i.capability == "absence"
    ]


@pytest.mark.parametrize(
    "event",
    [
        _off(5, 5, 1),
        _off(3, 31, 25),
        MaternityLeaveEvent(_DAY, date(2026, 8, 31)),
        PaternityLeaveEvent((_DAY,)),
        PollingDutyEvent((date(2026, 8, 9),), False),
        SicknessEpisode("e1", _DAY, date(2026, 8, 7)),
    ],
    ids=["day", "month at 1/22", "maternity", "paternity", "polling", "sickness"],
)
@pytest.mark.parametrize("ccnl", [_STAFF, _TRAVEL])
def test_a_day_of_the_month_asks_the_section(ccnl: str, event: WorkEvent) -> None:
    """At 1/22 or 1/26: from Monday 3 August Saturday 1 counts only at 1/26."""
    (issue,) = _asked(_run(event, ccnl=ccnl))
    assert (issue.code, issue.status.value, issue.blocks) == (
        "missing_fact",
        "incomplete",
        True,
    )
    assert issue.cause is not None
    assert issue.cause.value == "fact"
    assert issue.message == (
        "the CCNL sets the pay of a day by the section of the employer "
        "(EmployerProfile.legacy_section_applicable), which is not stated: the run "
        "divides the month by_22, the section in force, not by_26, the legacy one"
    )
    for legacy in (False, True):
        assert not _asked(_run(event, ccnl=ccnl, legacy=legacy))


@pytest.mark.parametrize(
    "events",
    [
        (),
        (_off(1, 31, 26),),
        (_off(5, 5, 1, rate="12.00"),),
        (_off(1, 31, 26), OvertimeEvent(_DAY, _D(1), hourly_rate=_D(5))),
        (DisciplinaryFineEvent(_DAY, _D(20)),),
    ],
    ids=["none", "whole month", "caller's rate", "month and hours", "fine"],
)
def test_nothing_by_the_day_does_not_ask(events: tuple[WorkEvent, ...]) -> None:
    """A month without pay, a rate of the caller, hours and fines divide nothing."""
    assert not _asked(_run(*events))


def test_a_month_in_part_asks_the_section() -> None:
    """Hired on 10 August, or promoted on the 17th: the days split the month."""
    hired = EmploymentPeriod(date(2026, 8, 10), None)
    assert len(_asked(_run(employment_period=hired, seniority=None))) == 1
    assert len(_asked(_run(promoted=True))) == 1


def test_a_covered_month_asks_the_section_only_for_an_event_by_the_day() -> None:
    """The hire misses only a Saturday and Sunday; a daily absence still divides."""
    hire = EmploymentPeriod(date(2026, 8, 3))
    assert not _asked(_run(employment_period=hire, seniority=None))
    assert len(_asked(_run(_off(5, 5, 1), employment_period=hire, seniority=None))) == 1


def test_a_month_without_pay_beside_a_day_paid_asks() -> None:
    """The polling day of a month without work is still paid by the day."""
    result = _run(_off(1, 31, 26), PollingDutyEvent((date(2026, 8, 9),), False))
    assert len(_asked(result)) == 1


def test_a_week_of_six_days_is_a_26th_in_both() -> None:
    """Art. 61 c. 3 divides by 26 for the non-travelling staff on six days."""
    assert not _asked(_run(_off(5, 5, 1), full_time_week_days=6))
    assert _asked(_run(_off(5, 5, 1), full_time_week_days=6, ccnl=_TRAVEL))


def test_another_ccnl_has_one_quota() -> None:
    """Commercio has no sections."""
    assert not _asked(
        _run(_off(5, 5, 1), ccnl="commercio-confcommercio", level_code="4")
    )
