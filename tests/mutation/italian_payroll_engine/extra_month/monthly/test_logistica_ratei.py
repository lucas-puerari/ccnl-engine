"""The ratei a craft firm of Logistica pays with the month, by written consent."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import MonthlyRateiEvent, WorkEvent
from italian_payroll_engine.extra_month.monthly.rules import monthly_days
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.extra_month.builders_logistica import (
    STAFF,
    calculate,
    employer,
    employment,
    ratei,
)

if TYPE_CHECKING:
    from italian_payroll_engine.inputs import PeriodState

_CRAFT = "artigianato"
_BOTH = {"thirteenth": Decimal("163.05"), "fourteenth": Decimal("162.24")}


def _consent(month: int) -> MonthlyRateiEvent:
    return MonthlyRateiEvent(date(2026, month, 15))


def _months(last: int, ended: date | None = None) -> PeriodState:
    """Return the state after the months to ``last``, each paid by consent.

    Returns:
        The closing state of the last one.
    """
    worker, state = employment(STAFF, ended=ended), fresh_tax_year(2026)
    for month in range(1, last + 1):
        run = PayrollRun.regular(2026, month)
        state = calculate(
            worker, _CRAFT, run, _consent(month), state=state
        ).closing_state
    return state


def test_the_days_of_a_month_paid_so() -> None:
    """Every day of the month of the event, and no other event counts."""
    days = monthly_days([_consent(2)])

    assert days == {date(2026, 2, day) for day in range(1, 29)}
    assert monthly_days(()) == frozenset()


def test_the_date_must_be_a_date() -> None:
    """A text in place of the day is refused by the name of the field."""
    with pytest.raises(InvalidInputError, match=r"MonthlyRateiEvent\.event_date"):
        MonthlyRateiEvent("2026-06-01")  # type: ignore[arg-type]


def test_the_month_pays_its_twelfths_and_says_why() -> None:
    """June: one twelfth of each, by the clause of the craft section."""
    result = calculate(
        employment(STAFF), _CRAFT, PayrollRun.regular(2026, 6), _consent(6)
    )
    (decision,) = [d for d in result.decisions if d.reason_code == "monthly_ratei"]

    assert ratei(result) == _BOTH
    assert decision.capability == "base_salary"
    assert decision.status is CalculationStatus.FINAL
    assert decision.rule is not None
    assert decision.rule.endswith(":work_rules.monthly_extra_months")
    assert decision.rule_version
    assert dict(decision.inputs) == {"month": "2026-06"}
    assert decision.source is not None
    assert decision.source.page == "111"


def test_a_month_without_the_consent_pays_none() -> None:
    """The ratei stay for the extra month."""
    run = PayrollRun.regular(2026, 6)

    assert ratei(calculate(employment(STAFF), _CRAFT, run)) == {}


def test_a_month_not_matured_pays_none() -> None:
    """Hired on 19 June: 12 days, no month of service."""
    worker = employment(STAFF, date(2026, 6, 19))

    assert (
        ratei(calculate(worker, _CRAFT, PayrollRun.regular(2026, 6), _consent(6))) == {}
    )


def test_out_of_the_craft_section_it_is_refused() -> None:
    """The refusal names the clause, its day and what to do."""
    with pytest.raises(MissingRuleError) as refused:
        calculate(employment(STAFF), None, PayrollRun.regular(2026, 6), _consent(6))

    assert str(refused.value).endswith(
        ": the CCNL does not let this employer pay the extra months by the month"
    )
    assert refused.value.as_of == date(2026, 6, 15)
    assert refused.value.feature == "base_salary"
    assert refused.value.remediation == (
        "Leave the event out, or state the sub-sector of the employer."
    )


def test_the_end_pays_only_what_the_months_did_not() -> None:
    """The end on 31 March, with and without the consent in March itself."""
    ended = date(2026, 3, 31)
    state, run = _months(2, ended), PayrollRun.regular(2026, 3)
    left = {"thirteenth": Decimal("163.05"), "fourteenth": Decimal("1135.66")}
    worker = employment(STAFF, ended=ended)

    assert ratei(calculate(worker, _CRAFT, run, state=state)) == left
    assert ratei(calculate(worker, _CRAFT, run, _consent(3), state=state)) == left


def test_the_tax_of_the_month_counts_the_ratei_paid_once() -> None:
    """The projected year is the same with and without the consent.

    With the ratei of January paid in January the payments still planned have one
    twelfth less of each, so the income of the year does not grow.  The month
    takes the 23% of its own ratei alone: 325.29 less the INPS of 9.19%, 29.89,
    gives 295.40 and 67.94, 137.12 + 67.95 with the cents of the year.
    """
    run = PayrollRun.regular(2026, 1)
    plain = calculate(employment(STAFF), _CRAFT, run)
    paid = calculate(employment(STAFF), _CRAFT, run, _consent(1))
    gross = paid.period_gross - plain.period_gross
    tax = {
        name: next(i.amount for i in r.pay_items if i.item_id.startswith("irpef_"))
        for name, r in (("plain", plain), ("paid", paid))
    }

    assert gross == Decimal("325.29")
    assert (tax["plain"], tax["paid"]) == (Decimal("137.12"), Decimal("205.07"))


def _plan(
    events: dict[int, tuple[WorkEvent, ...]], ended: date | None = None
) -> dict[str, tuple[Decimal, dict[str, Decimal]]]:
    plan = CompetenceYearPlan(
        year=2026,
        employment=employment(STAFF, ended=ended),
        employer=employer(_CRAFT),
        opening_state=fresh_tax_year(2026),
        periods={m: PeriodFacts(events=e) for m, e in events.items()},
    )
    year = PayrollEngine.bundled().calculate_competence_year(plan)
    return {
        str(r.run.run_id): (r.period_gross, ratei(r))
        for r in year.period_results
        if r.run is not None
    }


def test_the_plan_of_the_year_pays_as_the_months_do() -> None:
    """February and March by consent: ten twelfths left to each extra month."""
    runs = _plan({m: (_consent(m),) for m in (2, 3)})

    assert [runs[f"2026-{m:02}-regular"][1] for m in (1, 2, 3, 4)] == [
        {},
        _BOTH,
        _BOTH,
        {},
    ]
    # 1,916.84 * 10 / 12 = 1,597.37, EPA 25.00 and, for the 13th, EDR 8.08.
    assert runs["2026-06-fourteenth"][0] == Decimal("1622.37")
    assert runs["2026-12-thirteenth"][0] == Decimal("1630.45")


def test_the_plan_leaves_the_last_month_to_the_end() -> None:
    """The end on 31 March pays March once, with the months before it."""
    runs = _plan({m: (_consent(m),) for m in (2, 3)}, date(2026, 3, 31))

    assert runs["2026-02-regular"][1] == _BOTH
    # January and March of the 13th; eight of the nine months of the 14th.
    assert runs["2026-03-regular"][1] == {
        "thirteenth": Decimal("326.09"),
        "fourteenth": Decimal("1297.89"),
    }
