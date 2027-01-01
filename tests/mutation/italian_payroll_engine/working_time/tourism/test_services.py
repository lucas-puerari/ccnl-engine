"""The trattamento integrativo speciale on a Turismo Federalberghi payslip.

Level 4, January 2026, a tourism employer, 2025 income 30,000, requested:
6 night hours on 1660.69 / 172 = 9.6552 an hour, premium 14.48: base 72.41,
15% = 10.86.  Two overtime hours on 6 January, a holiday of
art. 127, take the 30% of the overtime (CCNL 2010 art. 219 c. 1) and the 20%
of the holiday work (art. 220 c. 1):
2 x 9.6552 x 1.50 = 28.97, 15% = 4.35.  The law takes 15% of the gross pay
"in relazione al lavoro notturno e alle prestazioni di lavoro straordinario
[...] effettuate nei giorni festivi" (L. 199/2025 art. 1 c. 18), so of the
whole 28.97.  The supplement is not income: the net pay grows by 15.21, posted
on the credits account with codice tributo 1702.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.decision.models import IssueCause
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import (
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import PriorYearTaxFacts
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.reconciliation.validators import reconcile
from italian_payroll_engine.regime.models import EmployerActivity
from italian_payroll_engine.run.types import PeriodId

_EVENTS = (
    NightShiftEvent(date(2026, 1, 8), hours=Decimal(6)),
    OvertimeEvent(date(2026, 1, 6), Decimal(2), kind=OvertimeKind.HOLIDAY),
)
_REQUEST = PeriodCalculationRequest(
    employer=EmployerProfile(
        headcount=Headcount(20), activity=EmployerActivity.TOURISM
    ),
    period_id=PeriodId(2026, 1),
    payment_date=date(2026, 1, 27),
    ccnl_id="turismo-federalberghi",
    level_code="4",
    opening_state=PeriodState.zero(),
    roles=frozenset(),
    events=_EVENTS,
    prior_year=PriorYearTaxFacts(
        employment_income=Decimal(30_000), special_supplement_requested=True
    ),
)


def _run(request: PeriodCalculationRequest = _REQUEST) -> PeriodResult:
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    assert isinstance(result, PeriodResult)
    return result


def test_the_supplement_is_a_credit_out_of_income() -> None:
    """10.86 and 4.35 on the credits account, code 1702, net + 15.21."""
    paid = _run()
    none = _run(replace(_REQUEST, prior_year=PriorYearTaxFacts(Decimal(30_000))))
    credited = [
        (e.amount, e.remittance_code)
        for e in paid.ledger_entries
        if e.account is AccountKind.CREDITS
    ]

    assert credited == [(Decimal("10.86"), "1702"), (Decimal("4.35"), "1702")]
    assert paid.period_net - none.period_net == Decimal("15.21")
    assert [
        d.amount for d in paid.decisions if d.capability == "special_supplement"
    ] == [Decimal("10.86"), Decimal("4.35")]
    assert reconcile(paid, PeriodState.zero()).ok


def test_above_the_cap_nothing_is_paid() -> None:
    """2025 income 45,000: a decision, no credit."""
    facts = PriorYearTaxFacts(Decimal(45_000), special_supplement_requested=True)
    result = _run(replace(_REQUEST, prior_year=facts))

    assert {
        d.reason_code for d in result.decisions if d.capability == "special_supplement"
    } == {"income_above_cap"}
    assert not [e for e in result.ledger_entries if e.account is AccountKind.CREDITS]


def test_an_unknown_activity_or_income_is_a_missing_fact() -> None:
    """The request alone does not settle it."""
    no_activity = _run(
        replace(_REQUEST, employer=EmployerProfile(headcount=Headcount(20)))
    )
    no_income = _run(
        replace(
            _REQUEST, prior_year=PriorYearTaxFacts(special_supplement_requested=True)
        )
    )

    assert {
        i.fact for i in no_activity.issues if i.capability == "special_supplement"
    } == {"activity"}
    assert {
        i.fact for i in no_income.issues if i.capability == "special_supplement"
    } == {"employment_income"}


def test_the_credit_line_shows_its_base_and_its_law() -> None:
    """One line of 10.86, 15% of the 72.41 of the night hours."""
    paid = _run()

    item = next(i for i in paid.pay_items if i.kind == "tax_credit_item")
    night = next(d for d in paid.decisions if d.capability == "special_supplement")
    assert (item.quantity, item.source) == (Decimal(1), "L. 199/2025 art. 1 c. 18")
    assert set(night.inputs) == {"base", "rate"}
    assert money(Decimal(str(night.inputs["base"]))) == Decimal("72.41")
    assert night.inputs["rate"] == Decimal("0.15")


def test_a_decision_not_to_pay_has_no_base() -> None:
    """Above the cap the base is not computed."""
    facts = PriorYearTaxFacts(Decimal(45_000), special_supplement_requested=True)
    result = _run(replace(_REQUEST, prior_year=facts))

    assert {
        d.inputs["base"]
        for d in result.decisions
        if d.capability == "special_supplement"
    } == {Decimal(0)}


def test_a_missing_fact_and_a_missing_base_differ_in_cause() -> None:
    """The activity is a fact to state; an amount without hours is a condition."""
    no_activity = _run(
        replace(_REQUEST, employer=EmployerProfile(headcount=Headcount(20)))
    )
    no_hours = _run(
        replace(
            _REQUEST,
            events=(
                NightShiftEvent(date(2026, 1, 8), supplement_amount=Decimal(10)),
            ),
        )
    )

    assert {
        i.cause for i in no_activity.issues if i.capability == "special_supplement"
    } == {IssueCause.FACT}
    assert [
        (i.code, i.cause)
        for i in no_hours.issues
        if i.capability == "special_supplement"
    ] == [("special_supplement_base_unknown", IssueCause.CONDITION)]
