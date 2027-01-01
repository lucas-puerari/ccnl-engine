"""The pay taxed apart in a month whose taxable cannot hold it.

Turismo Federalberghi, level 4, July 2026, an employer of 20 people: the INPS
of the worker is 9.19% + 0.30% + 0.26667% = 9.75667% of the base.  The
employer is stated outside tourism, whose supplements the 15% leaves out (L.
199/2025 art. 1 c. 10): a hotel has no such tax.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import (
    AbsenceEvent,
    BonusEvent,
    HolidayWorkEvent,
    MaternityLeaveEvent,
    NightShiftEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmployerActivity,
    EmploymentPeriod,
    EmploymentSector,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.results import AccountKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

type _Event = (
    AbsenceEvent
    | BonusEvent
    | HolidayWorkEvent
    | MaternityLeaveEvent
    | NightShiftEvent
    | SicknessEpisode
)

_D = Decimal
_HIRED = date(2025, 1, 1)
_DAY = date(2026, 7, 15)
_NO_PAY = AbsenceEvent(
    date(2026, 7, 1), _D(184), end_date=date(2026, 7, 31), no_pay_due=True
)
_ONE_DAY = AbsenceEvent(
    date(2026, 7, 1), _D(200), end_date=date(2026, 7, 31), working_days=25
)
_NIGHT = NightShiftEvent(event_date=_DAY, supplement_amount=_D(100))
_HOLIDAY = HolidayWorkEvent(event_date=_DAY, supplement_amount=_D(100))
_INCREASE = BonusEvent(
    event_date=_DAY,
    amount=_D(100),
    kind="contract_renewal",
    agreement_signed_on=date(2024, 7, 5),
)


def _july(
    *events: _Event, hours: int | None = None, income: int | None = 30000
) -> PeriodResult:
    """Return July 2026, of a worker paid by the hour when ``hours`` are given.

    Returns:
        The run, on services of eight hours.
    """
    worked = None
    if hours is not None:
        worked = ContributableHours(_D(hours), services=(_D(8),) * (hours // 8))
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 28),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset() if hours is None else frozenset({"extra"}),
                pension_fund=NoPensionFund(),
                sector=EmploymentSector.PRIVATE,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), activity=EmployerActivity.OTHER
            ),
            prior_year=PriorYearTaxFacts(
                employment_income=None if income is None else _D(income)
            ),
            facts=PeriodFacts(
                events=events,
                ordinary_hours_worked=worked,
                hourly_pay_elements=None if hours is None else _D(0),
            ),
        )
    )


def _apart(result: PeriodResult) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    """Return what the run taxes at 5% and at 15%, the taxes and the taxable.

    Returns:
        ``(at 5%, at 15%, substitute taxes, ordinary taxable)``.
    """
    cash = result.closing_state.cash
    taxes = (
        e.amount
        for e in result.ledger_entries
        if e.account is AccountKind.SUBSTITUTE_TAX
    )
    return (
        cash.earnings.renewal_taxed,
        cash.work_time_regime.used,
        sum(taxes, _D(0)),
        cash.earnings.taxable,
    )


@pytest.mark.parametrize("supplement", [_NIGHT, _HOLIDAY])
def test_a_supplement_alone_is_taxed_net_of_its_contributions(
    supplement: _Event,
) -> None:
    """100 less 9.76 of INPS: 90.24 at 15%, 13.54, and nothing ordinary."""
    result = _july(_NO_PAY, supplement)
    assert _apart(result) == (_D(0), _D("90.24"), _D("13.54"), _D(0))
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "notte_festivi_turni_substitute_tax"
    )
    assert decision.inputs["eligible_amount"] == _D("90.24")
    assert decision.inputs["ordinary_amount"] == _D("9.76")
    assert decision.inputs["taxable_left"] == _D("90.24")
    assert decision.amount == _D("13.54")


def test_an_increase_alone_is_taxed_net_of_its_contributions() -> None:
    """90.24 at 5%, 4.51."""
    assert _apart(_july(_NO_PAY, _INCREASE)) == (
        _D("90.24"),
        _D(0),
        _D("4.51"),
        _D(0),
    )


def test_the_supplement_gives_way_to_the_increase() -> None:
    """INPS 19.51 on 200: 100 at 5% and 80.49 at 15%, 5.00 and 12.07."""
    assert _apart(_july(_NO_PAY, _NIGHT, _INCREASE)) == (
        _D(100),
        _D("80.49"),
        _D("17.07"),
        _D(0),
    )


def test_two_supplements_share_what_is_left_in_their_order() -> None:
    """INPS 19.51 on 200: 100 of the first and 80.49 of the second.

    15.00 and 12.07.
    """
    assert _apart(_july(_NO_PAY, _NIGHT, _HOLIDAY)) == (
        _D(0),
        _D("180.49"),
        _D("27.07"),
        _D(0),
    )


def test_the_increment_of_the_minimo_goes_before_the_supplements() -> None:
    """One day of 26 paid, 65.22, and 1,200 of nights.

    INPS on 1,265 is 123.42.  The taxable is 1,265.22 - 123.42 = 1,141.80:
    5.58 of the increment at 5% (145 x 1/26), 0.28, and 1,136.22 at 15%,
    170.43.
    """
    nights = NightShiftEvent(event_date=_DAY, supplement_amount=_D(1200))
    assert _apart(_july(_ONE_DAY, nights)) == (
        _D("5.58"),
        _D("1136.22"),
        _D("170.71"),
        _D(0),
    )


def test_a_taxable_that_holds_them_all_changes_nothing() -> None:
    """A whole month: 145 and 100 at 5%, 100 at 15%, and no bound recorded."""
    result = _july(_NIGHT, _INCREASE)
    at_5, at_15, taxes, _ = _apart(result)
    assert (at_5, at_15) == (_D(245), _D(100))
    assert taxes == _D("7.25") + _D(5) + _D(15)
    assert not any("taxable_left" in d.inputs for d in result.decisions)


def _increment(result: PeriodResult) -> Decimal | str:
    (decision,) = (
        d for d in result.decisions if d.capability == "rinnovo_substitute_tax"
    )
    return decision.inputs["eligible_amount"]


def test_paid_by_the_hour_the_top_up_adds_its_increment() -> None:
    """88 hours at 15.58, 1,371.04, and two weeks of sickness.

    In the hours: 1,371.04 x 145 / 1,695.69 = 117.24.  The employer pays
    115.01 and 195.66 of the sick days: 310.67 x 145 / 1,695.69 = 26.57.
    """
    sick = SicknessEpisode("s", date(2026, 7, 6), date(2026, 7, 19))
    assert _increment(_july(hours=88)) == _D("117.24")
    assert _increment(_july(sick, hours=88)) == _D("143.81")


def test_paid_by_the_hour_a_month_of_top_up_alone_is_assessed() -> None:
    """No hour worked in a month of maternity: 142.37 topped up.

    142.37 x 145 / 1,695.69 = 12.17, taxed 0.61.  A missing income is asked
    for, as in a month with hours; a month without a top-up asks nothing.
    """
    leave = MaternityLeaveEvent(date(2026, 6, 2), date(2026, 11, 2))
    known, unknown = _july(leave, hours=0), _july(leave, hours=0, income=None)
    assert _increment(known) == _D("12.17")
    assert _apart(known)[2] == _D("0.61")
    assert "rinnovo_eligibility_unknown" not in {i.code for i in known.issues}
    asked = [i for i in unknown.issues if i.code == "rinnovo_eligibility_unknown"]
    assert [i.fact for i in asked] == ["employment_income"]
    none = _july(hours=0, income=None)
    assert "rinnovo_eligibility_unknown" not in {i.code for i in none.issues}
