"""Which workers a health fund covers: contract, fixed-term length, hours."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.fund.contractual.policies import falls_short
from italian_payroll_engine.fund.health.coverage.rules import excluded as _excluded
from italian_payroll_engine.fund.health.models import ContractualFund
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_ONE = {"periods": [{"valid_from": "2020-01-01", "valid_until": None, "value": "1"}]}
_PROVENANCE = {"status": "assumed", "location": None, "note": "test"}


def _fund(**fields: object) -> ContractualFund:
    return ContractualFund.model_validate({
        "code": "fund",
        "description": "fund",
        "employer": {"monthly": _ONE},
        "provenance": _PROVENANCE,
        **fields,
    })


def _ctx(
    contract: object,
    ends: date | None = None,
    hours: int | None = None,
    probation: date | None = None,
    competence: date = date(2026, 3, 1),
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                employer=SimpleNamespace(subsector=None),
                contract_type=contract,
                employment_period=EmploymentPeriod(
                    date(2026, 1, 15), ends, probation_until=probation
                ),
                weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
                fund_opt_ins=None,
            ),
            contract=SimpleNamespace(tctx=SimpleNamespace(competence=competence)),
        ),
    )


@pytest.mark.parametrize(
    ("ends", "out"),
    [(date(2027, 1, 13), True), (date(2027, 1, 14), False), (None, False)],
)
def test_a_fixed_term_must_reach_the_months(ends: date | None, out: bool) -> None:
    """Twelve months from 15 January end on 14 January, the last day of work."""
    fund = _fund(minimum_fixed_term_months=12)
    assert excluded(fund, _ctx(FixedTerm(renewals=0), ends)) is out


@pytest.mark.parametrize(
    ("ends", "out"),
    [(date(2027, 1, 14), True), (date(2027, 1, 15), False), (None, False)],
)
def test_a_fund_of_more_than_the_months_leaves_out_exactly_those(
    ends: date | None, out: bool
) -> None:
    """'Superiore a 12 mesi': a day more than the twelve months."""
    fund = _fund(minimum_fixed_term_months=12, fixed_term_over_months=True)
    assert excluded(fund, _ctx(FixedTerm(renewals=0), ends)) is out


def excluded(fund: ContractualFund, ctx: RunContext) -> bool:
    """Read the request and the day of a run.

    Returns:
        Whether the fund leaves the worker out.
    """
    return _excluded(fund, ctx.request, ctx.contract.tctx.competence)


@pytest.mark.parametrize("alone", [True, False])
def test_the_length_first_agreed_binds_only_where_the_fund_says_so(alone: bool) -> None:
    """Two months made twelve: short for a fund of the first term alone."""
    contract = FixedTerm(renewals=0, first_term_ends_on=date(2026, 3, 14))
    fund = _fund(minimum_fixed_term_months=12, first_term_alone=alone)

    assert excluded(fund, _ctx(contract, date(2027, 1, 14))) is alone
    assert excluded(fund, _ctx(contract)) is alone
    assert excluded(fund, _ctx(FixedTerm(renewals=0), date(2027, 1, 14))) is False


def test_the_length_binds_only_a_fixed_term() -> None:
    """A permanent contract with a stated end is not measured."""
    fund = _fund(minimum_fixed_term_months=12)
    assert excluded(fund, _ctx(Permanent(), date(2026, 3, 1))) is False


@pytest.mark.parametrize(("hours", "out"), [(18, True), (19, False), (None, False)])
def test_short_part_time_is_left_out(hours: int | None, out: bool) -> None:
    """Below the weekly hours the worker is not covered; full time is."""
    fund = _fund(minimum_weekly_hours="19")
    assert excluded(fund, _ctx(Permanent(), hours=hours)) is out


def test_a_permanent_only_fund_leaves_out_a_fixed_term() -> None:
    """The contract check comes first."""
    assert excluded(_fund(permanent_only=True), _ctx(FixedTerm(renewals=0))) is True


@pytest.mark.parametrize(
    ("start", "last", "months"),
    [
        (date(2026, 1, 1), date(2026, 12, 31), 12),
        (date(2026, 1, 15), date(2027, 1, 14), 12),
        (date(2026, 4, 1), date(2026, 12, 31), 9),
        (date(2026, 1, 28), date(2026, 2, 27), 1),
        (date(2026, 1, 29), date(2026, 2, 28), 1),
        (date(2026, 1, 31), date(2026, 2, 28), 1),
        (date(2028, 1, 31), date(2028, 2, 29), 1),
        (date(2026, 10, 31), date(2026, 11, 30), 1),
        (date(2026, 11, 30), date(2027, 2, 28), 3),
        (date(2026, 12, 1), date(2026, 12, 31), 1),
    ],
    ids=str,
)
def test_the_months_end_on_the_day_before_that_of_the_start(
    start: date, last: date, months: int
) -> None:
    """A term to ``last`` is exactly the months, a day less is short of them."""
    day = timedelta(days=1)

    assert falls_short(start, last - day, months, over=False) is True
    assert falls_short(start, last, months, over=False) is False
    assert falls_short(start, last, months, over=True) is True
    assert falls_short(start, last + day, months, over=True) is False


@pytest.mark.parametrize(
    ("excludes", "probation", "out"),
    [
        (True, date(2026, 3, 1), True),
        (True, date(2026, 2, 28), False),
        (True, None, False),
        (False, date(2026, 3, 31), False),
    ],
)
def test_a_month_starting_in_probation_is_left_out(
    excludes: bool, probation: date | None, out: bool
) -> None:
    """March is left out when the probation reaches its first day."""
    fund = _fund(excludes_probation=excludes)
    assert excluded(fund, _ctx(Permanent(), probation=probation)) is out
