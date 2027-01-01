"""The additional 1% IVS over a year: monthly charge and conguaglio.

D.L. 384/1992 art. 3-ter, as INPS applies it:

- circ. 6/2026 par. 5: the band of 2026 is 56,224.00, "rapportato a dodici
  mesi" 4,685.00, and "deve essere osservato il criterio della
  mensilizzazione";
- circ. 7/2010 par. 3 and msg. 5327/2015 par. 2.1: each month the 1% is due
  on the pay of the month above 4,685.00, "senza tenere conto del
  superamento del tetto minimo su base annua";
- msg. 5327/2015 par. 2.3 and circ. 156/2025 par. 5: the conguaglio settles
  the 1% of the year at year end or "con la denuncia relativa al mese nel
  corso del quale è cessato il rapporto di lavoro", credit or debit.

Metalmeccanico C3 at an industrial employer of 50, every other fact explicit
(:mod:`tests.knowledge.italian_payroll_engine.period.builders`).  The C3
minimum from June 2026 is
2,211.43
(``tests.knowledge.italian_payroll_engine.period.oracles``).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.additional_ivs.rules import (
    AdditionalIvsPosition,
)
from italian_payroll_engine.contribution.additional_ivs.services import (
    FACT,
    UNKNOWN_CODE,
    additional_ivs_position,
    additional_ivs_rules,
)
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.run.models import PayrollRun
from tests.knowledge.italian_payroll_engine.period.builders import (
    CONCIA_D2,
    FACTS,
    competence_year,
    regular_run,
)
from tests.knowledge.italian_payroll_engine.support import ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import CompetenceYearResult, PeriodFacts, PeriodResult
    from italian_payroll_engine.contribution.rate.models import InpsRates
    from italian_payroll_engine.period.context.services import RunContext

pytestmark = pytest.mark.legal_scenario

_ZERO = Decimal(0)
_CENT = Decimal("0.01")
_MONTHLY = "addizionale_1pct"
_SETTLEMENT = "addizionale_1pct_conguaglio"
_MONTHLY_THRESHOLD = Decimal("4685.00")
_ANNUAL_THRESHOLD = Decimal("56224.00")


def _bonus(month: int, amount: Decimal) -> PeriodFacts:
    return replace(FACTS, events=(BonusEvent(date(2026, month, 15), amount),))


def _year(
    started_on: date,
    periods: dict[int, PeriodFacts],
    ended_on: date | None = None,
) -> CompetenceYearResult:
    return ENGINE.calculate_competence_year(
        competence_year(
            employment=replace(
                CONCIA_D2,
                category=None,
                ccnl_id="metalmeccanico-federmeccanica",
                level_code="C3",
                employment_period=EmploymentPeriod(started_on, ended_on),
            ),
            periods=periods,
        )
    )


def _component(result: PeriodResult, name: str) -> Decimal:
    return sum(
        (c.amount for c in result.contribution_breakdown.components if c.name == name),
        _ZERO,
    )


def _additional(result: PeriodResult) -> Decimal:
    return _component(result, _MONTHLY) + _component(result, _SETTLEMENT)


def _inps_base(result: PeriodResult) -> Decimal:
    (decision,) = (d for d in result.decisions if d.capability == "inps_employee")
    base = decision.inputs["base"]
    assert isinstance(base, Decimal)
    return base


def test_december_gives_back_the_1pct_of_a_bonus_month() -> None:
    """Hired 1 June, 10,000 bonus in June: the year stays below the band.

    June: 2,211.43 + 10,000 = 12,211.43; 12,211.43 - 4,685 = 7,526.43,
    x 1% = 75.2643 -> 75.26.  July to November pay 2,211.43, below
    4,685: nothing.  The year is at most 7 x 2,211.43 + 10,000 + a full
    tredicesima of 2,211.43 = 27,691.44, below 56,224: nothing is due, and
    December gives back the 75.26.
    """
    year = _year(date(2026, 6, 1), {6: _bonus(6, Decimal(10_000))})
    runs = year.period_results
    june = next(r for r in runs if r.period_id.month == 6)
    december = [r for r in runs if r.period_id.month == 12]

    assert _component(june, _MONTHLY) == Decimal("75.26")
    assert all(_additional(r) == _ZERO for r in runs if 6 < r.period_id.month < 12)
    assert sum((_component(r, _SETTLEMENT) for r in december), _ZERO) == Decimal(
        "-75.26"
    )
    assert sum((_additional(r) for r in runs), _ZERO) == _ZERO


def test_december_charges_a_year_above_the_band_paid_below_the_month() -> None:
    """Full year, a bonus every month: each month stays below 4,685.

    No month pays more than 2,211.43 + 2,450 = 4,661.43 (the C3 minimum
    rises to 2,211.43 in June and is lower before); November also pays two
    Sunday quotas of 1/26 (CCNL art. 9), 170.11, so its bonus is 2,280:
    2,381.54 + 2,280 = 4,661.54; October pays one, 85.06, for 4 October, and
    its bonus is 2,360: 2,296.49 + 2,360 = 4,656.49.  No month charges the
    1%.  The year, read from the INPS bases of the runs, ends above 56,224
    with the tredicesima; the December runs charge 1% of the excess, the whole
    1% of the year (msg. 5327/2015 par. 2.3).
    """
    sunday_quotas = {10: 2360, 11: 2280}
    periods = {m: _bonus(m, Decimal(sunday_quotas.get(m, 2450))) for m in range(1, 13)}
    year = _year(date(2026, 1, 1), periods)
    runs = year.period_results
    year_base = sum((_inps_base(r) for r in runs), _ZERO)
    due = ((year_base - _ANNUAL_THRESHOLD) * Decimal("0.01")).quantize(
        _CENT, rounding=ROUND_HALF_UP
    )

    assert all(
        _inps_base(r) < _MONTHLY_THRESHOLD for r in runs if r.period_id.month < 12
    )
    assert all(_additional(r) == _ZERO for r in runs if r.period_id.month < 12)
    assert year_base > _ANNUAL_THRESHOLD
    assert sum((_additional(r) for r in runs), _ZERO) == due
    assert due > _ZERO


def test_the_month_of_termination_settles_the_year() -> None:
    """Hired 1 June, 10,000 bonus in June, employment ends 30 September.

    June charges 75.26 (as above); the year, at most 4 x 2,211.43 +
    10,000 + ratei, is far below 56,224, so the runs of September, the
    month the employment ends, give the 75.26 back and nothing is left to
    settle in the year.
    """
    year = _year(
        date(2026, 6, 1),
        {6: _bonus(6, Decimal(10_000))},
        ended_on=date(2026, 9, 30),
    )
    runs = year.period_results
    september = [r for r in runs if r.period_id.month == 9]

    assert sum((_component(r, _SETTLEMENT) for r in september), _ZERO) == Decimal(
        "-75.26"
    )
    assert sum((_additional(r) for r in runs), _ZERO) == _ZERO


def _with_other_employers(month: int) -> PeriodResult:
    """Return the run of ``month`` after 30,000 of base at another employer.

    The 1% the other employer withheld on it is not stated.

    Returns:
        The run.
    """
    employment = replace(
        CONCIA_D2,
        category=None,
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
    )
    request = regular_run(month, employment=employment)
    assert request.current_year is not None
    facts = replace(request.current_year, other_employment_inps_base=Decimal(30000))
    return ENGINE.calculate_period(replace(request, current_year=facts))


def test_a_settlement_without_the_others_1pct_names_the_fact() -> None:
    """December settles the year: the 1% of the other employer is missing."""
    (issue,) = (i for i in _with_other_employers(12).issues if i.code == UNKNOWN_CODE)
    assert issue.capability == "inps_employee"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.source is not None
    assert issue.fact == FACT


def test_a_month_that_settles_nothing_has_no_issue() -> None:
    """November does not settle the year: nothing is missing yet."""
    assert UNKNOWN_CODE not in {i.code for i in _with_other_employers(11).issues}


@pytest.mark.parametrize(("month", "base"), [(6, 4800), (7, 0)])
def test_position_carries_only_the_current_competence_month(
    month: int, base: int
) -> None:
    """The June base stays in June; own €2 and earlier employer €3 carry to July."""
    history = InpsBaseYtd(
        2026,
        own=Decimal(9000),
        other_employers=Decimal(500),
        additional_ivs=Decimal(2),
        other_employers_additional_ivs=Decimal(3),
        month=6,
        month_base=Decimal(4800),
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            payment=SimpleNamespace(run_id=PayrollRun.regular(2026, month).identifier),
            opening=PeriodState(accrual=EmploymentAccrualState(inps_bases=(history,))),
            request=SimpleNamespace(employment_period=None),
        ),
    )
    assert additional_ivs_position(ctx) == AdditionalIvsPosition(
        Decimal(base), Decimal(5)
    )


def test_the_1pct_rule_is_listed_with_its_record() -> None:
    """A sector with the 1% names it; one without lists nothing."""
    record = object()
    rates = cast(
        "InpsRates",
        SimpleNamespace(employee_additional=SimpleNamespace(provenance=record)),
    )
    assert additional_ivs_rules("inps", rates) == (
        ("inps:inps.employee_additional", record),
    )
    assert additional_ivs_rules("inps", None) == ()
    no_rule = cast("InpsRates", SimpleNamespace(employee_additional=None))
    assert additional_ivs_rules("inps", no_rule) == ()
