"""The average commissions of the extra months and of a producer's floor.

ABI art. 51 c. 4 adds 40% of the monthly equivalent of the flat mission
payments to the thirteenth; ASSIV art. 34 pays a producer at least the table of
the level, here as the ferie and the extra months of the year.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.events import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from italian_payroll_engine.variable_pay.commission.rules import (
    annual_floor,
    extra_month_chain,
    extra_month_commission,
    leave_commission,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_BANK = load_ccnl("bancari-abi")
_ASSIV = load_ccnl("vigilanza-privata-assiv")
_COHORT = frozenset({"acri_1999"})
_PRODUCER = frozenset({"produttore_esattore"})
_PAYDAY = date(2026, 3, 27)


def _request(
    level: str,
    roles: frozenset[str] | None,
    facts: CommissionFacts | None,
    events: tuple[object, ...] = (),
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            level_code=level,
            roles=roles,
            commission=facts,
            events=events,
            payment_date=_PAYDAY,
            weekly_hours=None,
            full_time_weekly_hours=None,
        ),
    )


def _mission(average: str, flat: str | None) -> CommissionFacts:
    return CommissionFacts(
        twelve_month_average=Decimal(average),
        flat_mission_monthly=None if flat is None else Decimal(flat),
    )


@pytest.mark.parametrize(
    ("kind", "level", "roles", "flat", "amount"),
    [
        pytest.param("thirteenth", "QD4", _COHORT, "50", "120", id="the-cohort"),
        pytest.param("thirteenth", "QD4", _COHORT, None, "100", id="no-mission"),
        pytest.param("thirteenth", "QD4", None, "50", "0", id="no-role"),
        pytest.param("thirteenth", "3A1", _COHORT, "50", "120", id="another-level"),
        pytest.param("thirteenth", "2A3", _COHORT, "50", "0", id="level-outside"),
        pytest.param("fourteenth", "QD4", _COHORT, "50", "0", id="fourteenth"),
    ],
)
def test_the_thirteenth_of_the_cohort_adds_the_share_of_the_mission(
    kind: str,
    level: str,
    roles: frozenset[str] | None,
    flat: str | None,
    amount: str,
) -> None:
    """100 of average and 40% of 50 of flat mission are 120."""
    request = _request(level, roles, _mission("100", flat))

    assert extra_month_commission(_BANK, request, kind) == Decimal(amount)


def test_a_run_without_commission_facts_has_no_mission_to_share() -> None:
    """Nothing stated, nothing added."""
    request = _request("QD4", _COHORT, None)

    assert extra_month_commission(_BANK, request, "thirteenth") == Decimal(0)


def test_a_ccnl_without_the_clause_on_levels_holds_no_average() -> None:
    """No work rules: neither the average nor the mission."""
    bare = _BANK.model_copy(update={"work_rules": None})
    request = _request("QD4", _COHORT, _mission("100", "50"))

    assert extra_month_commission(bare, request, "thirteenth") == Decimal(0)


def _table(ccnl: CCNL) -> Decimal:
    return ccnl.level_by_code("4").base_salary.value_at(_PAYDAY)


@pytest.mark.parametrize("over", [Decimal(-1), Decimal(1)], ids=["under", "over"])
def test_the_floor_is_the_greater_of_the_table_and_the_average(over: Decimal) -> None:
    """One euro under the table is paid the table, one over is paid itself."""
    average = _table(_ASSIV) + over
    request = _request("4", _PRODUCER, CommissionFacts(year_average=average))

    assert annual_floor(_ASSIV, request) == max(average, _table(_ASSIV))


@pytest.mark.parametrize("facts", [None, CommissionFacts()], ids=["none", "empty"])
def test_no_floor_without_the_average_of_the_year(
    facts: CommissionFacts | None,
) -> None:
    """The clause needs the average stated."""
    assert annual_floor(_ASSIV, _request("4", _PRODUCER, facts)) is None


def _series() -> TimeSeries:
    period = ValidityPeriod(
        valid_from=date(2020, 1, 1), valid_until=None, value=Decimal(5)
    )
    return TimeSeries(periods=(period,))


def test_the_floor_replaces_the_whole_chain_of_an_extra_month() -> None:
    """2,000 of average, and neither seniority nor the other elements."""
    chain = MonthlyPayChain(
        base=Decimal(1000),
        seniority=Decimal(40),
        allowances=(
            (Allowance(code="X", description="X", monthly=_series()), Decimal(5)),
        ),
    )
    request = _request("4", _PRODUCER, CommissionFacts(year_average=Decimal(2000)))
    replaced = extra_month_chain(chain, _ASSIV, request, "thirteenth")

    assert (replaced.base, replaced.seniority, replaced.allowances) == (
        Decimal(2000),
        Decimal(0),
        (),
    )


def test_the_ferie_of_a_producer_hold_what_the_floor_adds_to_the_fixed_part() -> None:
    """A day of ferie: 2,000 less the 1,000 fixed, over the divisor of the ferie."""
    facts = CommissionFacts(fixed_part=Decimal(1000), year_average=Decimal(2000))
    taken = LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.FERIE, Decimal(1))
    request = _request("4", _PRODUCER, facts, (taken,))
    work = _ASSIV.work_rules
    assert work is not None
    assert work.leave_rules is not None
    divisor = work.leave_rules.for_roles(_PRODUCER).termination.ferie_divisor  # type: ignore[union-attr]
    assert divisor is not None

    assert leave_commission(_ASSIV, request, date(2026, 3, 31)) == (
        Decimal(1000) / divisor
    ).quantize(Decimal("0.01"))


def test_a_producer_without_a_stated_fixed_part_is_paid_over_the_table() -> None:
    """The table of the month is the fixed part the floor is measured over."""
    facts = CommissionFacts(year_average=Decimal(2000))
    taken = LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.FERIE, Decimal(1))
    request = _request("4", _PRODUCER, facts, (taken,))

    assert leave_commission(_ASSIV, request, date(2026, 3, 31)) == (
        (Decimal(2000) - _table(_ASSIV)) / 26
    ).quantize(Decimal("0.01"))
