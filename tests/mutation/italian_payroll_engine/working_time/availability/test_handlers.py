"""Hand oracle: the availability allowance of an intermittent worker, Studi.

Art. 58 (text of 10 April 2026, PDF p. 81): "nella misura del 30% della
retribuzione. La base di calcolo è costituita dalla normale retribuzione
di cui all'art. 135 [...] e dai ratei di mensilità aggiuntive".  Level 4,
March 2026: 1,595.42 x 14 / 12 = 1,861.32; 30% of it for half a month =
279.20.  D.Lgs. 81/2015 art. 16: outside every institute, so the TFR base
stays; the TFR accrual only loses the 0.50% contribution on the 279.20
(L. 297/1982), 1.40.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.working_time.availability.handlers import (
    AvailabilityTerms,
    _base,
    _handle_availability,
)
from italian_payroll_engine.working_time.availability.inputs import (
    IntermittentAvailabilityEvent,
)
from italian_payroll_engine.working_time.availability.models import (
    IntermittentAvailability,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run

_DAY = date(2026, 3, 10)
_STUDI = ("studi-professionali-confprofessioni", "4")
_HALF = IntermittentAvailabilityEvent(_DAY, Decimal("0.5"))


def _account(result: object, account: AccountKind) -> Decimal:
    entries = result.ledger_entries  # type: ignore[attr-defined]
    return sum((e.amount for e in entries if e.account == account), Decimal(0))


@pytest.mark.census("studi-professionali-confprofessioni")
def test_half_a_month_of_availability_pays_thirty_percent() -> None:
    """30% of the normale retribuzione with the ratei, for half the month."""
    result = _run(_HALF, ccnl=_STUDI)
    (decision,) = (
        d
        for d in result.decisions
        if d.reason_code == "ccnl_intermittent_availability_applied"
    )
    assert decision.capability == "standby"
    assert decision.amount == Decimal("279.20")
    assert dict(decision.inputs) == {
        "rate": Decimal("0.30"),
        "monthly_pay": Decimal("1595.42"),
        "base": Decimal("1861.32"),
        "month_share": Decimal("0.5"),
    }
    (item,) = (i for i in result.pay_items if i.kind == "availability_earning")
    assert (item.amount, item.quantity) == (Decimal("279.20"), Decimal("0.5"))


@pytest.mark.census("studi-professionali-confprofessioni")
def test_the_allowance_is_taxed_but_stays_out_of_the_tfr_base() -> None:
    """Cash and contributions grow; the TFR only nets the 0.50% on it."""
    without, paid = _run(ccnl=_STUDI), _run(_HALF, ccnl=_STUDI)
    cash = _account(paid, AccountKind.CASH_EARNINGS)
    assert cash - _account(without, AccountKind.CASH_EARNINGS) == Decimal("279.20")
    tfr = _account(without, AccountKind.TFR_ACCRUAL)
    assert tfr - _account(paid, AccountKind.TFR_ACCRUAL) == Decimal("1.40")


def test_a_ccnl_without_the_allowance_is_rejected() -> None:
    """No rule: the run stops and points to a bonus."""
    with pytest.raises(MissingRuleError, match="no availability allowance"):
        _run(_HALF, ccnl=("metalmeccanico-federmeccanica", "C3"))


_RULE = IntermittentAvailability.model_validate({
    "rate": "0.30",
    "with_extra_months": False,
    "provenance": {"status": "missing"},
})
_TERMS = AvailabilityTerms(_RULE, "r", "1", Decimal(1200), None)


def test_without_the_ratei_the_base_is_the_monthly_pay() -> None:
    """A rule without the extra months takes the monthly pay alone."""
    assert _base(_HALF, _TERMS) == Decimal(1200)


def test_the_ratei_need_the_monthly_payments_of_the_ccnl() -> None:
    """With the ratei and no number of payments, the run stops."""
    rule = _RULE.model_copy(update={"with_extra_months": True})
    with pytest.raises(MissingRuleError, match="number of monthly payments"):
        _base(_HALF, replace(_TERMS, rule=rule))


@pytest.mark.parametrize("share", ["0", "1.01"])
def test_the_share_is_a_part_of_the_month(share: str) -> None:
    """Above 0 and at most 1."""
    with pytest.raises(InvalidInputError, match="month_share"):
        IntermittentAvailabilityEvent(_DAY, Decimal(share))


def _ctx(terms: AvailabilityTerms | None) -> _EventHandlerCtx:
    payment = date(2026, 4, 10)
    return _EventHandlerCtx(
        evt_id="availability",
        cp=CompetencePeriod(year=2026, month=3),
        payment_date=payment,
        resolver=bundled_policies(),
        context=PolicyContext(year=2026, as_of=payment),
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=Decimal(0),
        cumulative_taxed=Decimal(0),
        availability=terms,
    )


@pytest.mark.parametrize(
    ("terms", "ruleset"),
    [(None, None), (replace(_TERMS, rule=None), "r")],
    ids=["no-terms", "no-rule"],
)
def test_the_rejection_says_where_the_rule_is_missing(
    terms: AvailabilityTerms | None, ruleset: str | None
) -> None:
    """The error names the CCNL when known, the date and the way out."""
    with pytest.raises(MissingRuleError) as raised:
        _handle_availability(_HALF, _ctx(terms))

    error = raised.value
    assert (error.as_of, error.feature, error.ruleset) == (_DAY, "standby", ruleset)
    assert "bonus" in (error.remediation or "")


def test_the_missing_ratei_are_reported_on_the_day_of_the_event() -> None:
    """The gap is the one of 10 March."""
    rule = _RULE.model_copy(update={"with_extra_months": True})

    with pytest.raises(MissingRuleError) as raised:
        _base(_HALF, replace(_TERMS, rule=rule))

    assert (raised.value.as_of, raised.value.feature) == (_DAY, "standby")


def test_months_read_before_they_start_name_the_ccnl() -> None:
    """A number of payments known from 2027 only."""
    period = ValidityPeriod(
        valid_from=date(2027, 1, 1), valid_until=None, value=Decimal(14)
    )
    terms = replace(
        _TERMS,
        rule=_RULE.model_copy(update={"with_extra_months": True}),
        months=TimeSeries(periods=(period,)),
    )

    with pytest.raises(MissingRuleError) as raised:
        _base(_HALF, terms)

    assert (raised.value.ruleset, raised.value.feature) == ("r", "standby")


def test_the_record_cites_the_clause_and_the_posting_policy() -> None:
    """Half of 30% of 1,200 is 180, posted under a policy."""
    work = load_ccnl(_STUDI[0]).work_rules
    assert work is not None
    assert work.intermittent_availability is not None
    rule = work.intermittent_availability

    monthly = rule.model_copy(update={"with_extra_months": False})

    effect = _handle_availability(_HALF, _ctx(replace(_TERMS, rule=monthly)))

    policy = bundled_policies().resolve(
        "availability_earning", PolicyContext(year=2026, as_of=date(2026, 4, 10))
    )
    assert policy is not None
    (intent,) = effect.intents
    (decision,) = effect.decisions
    assert decision.amount == Decimal("180.00")
    assert intent.policy_decision_id == policy.policy_id
    assert rule.provenance.location is not None
    assert decision.source == rule.provenance.location
