"""The contribution of a new hire from the fourth month (Prevedi, 2025 accord).

A fraction of a month of 15 days or more counts whole, one under 15 days does
not (point 1); the contribution starts from the fourth month, that month paying
the three before too (point 2).  The clause covers the workers hired from
1 October 2025; a worker who already paid into the fund owes it from the first
month (point 4).  Rule of the tests: 15 days a month, 3 months of waiting.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.fund.contractual.deferral.models import ContributionDeferral
from italian_payroll_engine.fund.contractual.deferral.rules import (
    counted_months,
    deferral_issue,
    deferred_ratei,
    new_hire,
)
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_OWNER = RuleProvenance.model_validate({"status": "missing", "note": "Owner"})
_RULE = ContributionDeferral(
    hired_from=date(2025, 10, 1),
    months=3,
    month_minimum_days=15,
    provenance=_OWNER,
)


def _ctx(
    *,
    hired_on: date | None = date(2026, 1, 1),
    ended_on: date | None = None,
    month: tuple[int, int] = (2026, 1),
    paid_before: bool | None = None,
) -> RunContext:
    """Build the context of a run of ``month`` for a worker hired on ``hired_on``.

    Returns:
        The run context with the clause of the CCNL and the employment given.
    """
    period = None
    if hired_on is not None:
        period = EmploymentPeriod(started_on=hired_on, ended_on=ended_on)
    request = SimpleNamespace(
        employment_period=period,
        paid_into_fund_before=paid_before,
        period_id=SimpleNamespace(year=month[0], month=month[1]),
    )
    contribution = SimpleNamespace(deferral=_RULE)
    ccnl = SimpleNamespace(
        parameters=SimpleNamespace(contractual_fund_contribution=contribution)
    )
    return cast(
        "RunContext",
        SimpleNamespace(contract=SimpleNamespace(ccnl=ccnl), request=request),
    )


def test_full_months_each_count_one() -> None:
    """January to March, each a whole month of 15 days or more: 3 months."""
    assert counted_months(date(2026, 1, 1), date(2026, 3, 31), 15) == 3


def test_a_month_of_exactly_15_days_counts() -> None:
    """17 to 31 January is 15 days, which counts."""
    assert counted_months(date(2026, 1, 17), date(2026, 1, 31), 15) == 1


def test_a_month_of_14_days_does_not_count() -> None:
    """18 to 31 January is 14 days, under 15: 0 months."""
    assert counted_months(date(2026, 1, 18), date(2026, 1, 31), 15) == 0


def test_a_month_counts_from_its_first_day() -> None:
    """1 January to 15 February: January 31 days, February 15 days, both count."""
    assert counted_months(date(2026, 1, 1), date(2026, 2, 15), 15) == 2


def test_a_hire_of_the_first_months_is_waiting_and_counts_the_hire_month() -> None:
    """Hired 5 January: 27 days, one month counted, still waiting."""
    hire = new_hire(_ctx(hired_on=date(2026, 1, 5)))
    assert hire is not None
    assert hire.months == 1
    assert hire.counts is True
    assert hire.waiting
    assert not hire.catches_up


def test_the_fourth_month_catches_up_the_three_before() -> None:
    """Hired 1 January, April run: four months counted, April catches up."""
    hire = new_hire(_ctx(month=(2026, 4)))
    assert hire is not None
    assert hire.months == 4
    assert hire.counts is True
    assert not hire.waiting
    assert hire.catches_up


def test_a_hire_month_under_15_days_is_not_counted() -> None:
    """Hired 20 January: 12 days, no month counted and the run does not count."""
    hire = new_hire(_ctx(hired_on=date(2026, 1, 20)))
    assert hire is not None
    assert hire.months == 0
    assert hire.counts is False


def test_the_run_month_counts_from_the_first_day_of_the_employment() -> None:
    """Hired 1 February, ended 15 February: 15 days in the run month, counted."""
    ctx = _ctx(hired_on=date(2026, 2, 1), ended_on=date(2026, 2, 15), month=(2026, 2))
    hire = new_hire(ctx)
    assert hire is not None
    assert hire.months == 1
    assert hire.counts is True


def test_a_hire_before_the_clause_or_with_no_day_is_not_covered() -> None:
    """Hired 30 September 2025, before the clause; unknown day of hire: no deferral."""
    assert new_hire(_ctx(hired_on=date(2025, 9, 30))) is None
    assert new_hire(_ctx(hired_on=None)) is None


def test_a_hire_on_the_first_day_of_the_clause_is_covered() -> None:
    """Hired 1 October 2025, the first day of the clause: covered."""
    assert new_hire(_ctx(hired_on=date(2025, 10, 1))) is not None


def test_a_worker_who_already_paid_into_the_fund_is_not_covered() -> None:
    """Paid into the fund before: the deferral does not apply."""
    assert new_hire(_ctx(paid_before=True)) is None


def test_a_waiting_hire_is_noticed_as_unknown_before_contributions() -> None:
    """Hired 5 January, earlier contributions unknown: provisional notice, no block."""
    issue = deferral_issue(_ctx(hired_on=date(2026, 1, 5)))
    assert issue is not None
    assert issue.code == "fund_contributions_before_unknown"
    assert issue.capability == "pension_fund_contribution"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.FACT
    assert issue.fact == "paid_into_fund_before"
    assert issue.blocks is False


def test_the_fourth_month_is_noticed_too() -> None:
    """April, the month that catches up: the answer still changes, so noticed."""
    assert deferral_issue(_ctx(month=(2026, 4))) is not None


def test_after_the_fourth_month_nothing_changes() -> None:
    """May, the fifth month: the answer no longer changes, no notice."""
    assert deferral_issue(_ctx(month=(2026, 5))) is None


def test_a_known_history_or_no_clause_has_no_notice() -> None:
    """The earlier contributions stated, either way, or a worker not covered."""
    assert deferral_issue(_ctx(paid_before=False)) is None
    assert deferral_issue(_ctx(paid_before=True)) is None
    assert deferral_issue(_ctx(hired_on=date(2025, 9, 30))) is None


def test_the_ratei_paid_while_waiting_follow_the_fraction_rule_of_the_ccnl() -> None:
    """Edilizia ANCE impiegati hired 17 March 2026, July run (the fourth month).

    Only the quattordicesima of June (July to June) was paid since the hire.
    March has 15 days, which the deferral counts but art. 63-64 do not (a
    month counts with more than 15 days): April, May and June, 3 ratei.
    """
    assert _ratei(date(2026, 3, 17), (2026, 7)) == 3


def test_the_ratei_of_every_extra_month_paid_since_the_hire_add_up() -> None:
    """Hired 17 March 2026, read in January 2027.

    The quattordicesima of June 2026 holds April to June (3 ratei), the
    tredicesima of December 2026 April to December (9): 12 ratei.
    """
    assert _ratei(date(2026, 3, 17), (2027, 1)) == 12


def _ratei(hired_on: date, month: tuple[int, int]) -> int:
    """Return the deferred ratei of an Edilizia ANCE impiegato of level 3.

    Returns:
        The ratei at the run of ``month``.
    """
    request = SimpleNamespace(
        employment_period=EmploymentPeriod(started_on=hired_on),
        level_code="3",
        category=None,
        period_id=SimpleNamespace(year=month[0], month=month[1]),
    )
    contract = SimpleNamespace(
        ccnl=load_ccnl("edilizia-ance-impiegati"),
        tctx=SimpleNamespace(competence=date(month[0], month[1], 1)),
    )
    return deferred_ratei(
        cast("RunContext", SimpleNamespace(contract=contract, request=request))
    )
