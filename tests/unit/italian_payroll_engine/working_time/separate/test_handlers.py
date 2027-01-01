"""Separate work: minimum pay, posting, payroll bases and rejected rates."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.events import (
    SeparateWorkEvent,
    SeparateWorkKind,
    SeparateWorkTime,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import (
    PolicyContext,
    PolicyResolver,
    _Rule,
)
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.separate.handlers import _handle_separate_work
from italian_payroll_engine.working_time.separate.models import (
    SeparateWork,
    SeparateWorkRate,
)

_DAY = date(2026, 7, 7)
_ID = "informatica-pmi-unimatica"
_DETACHED = SeparateWorkKind.DETACHED_OVERTIME
_RATE = {
    "kind": "detached_overtime",
    "time": "day",
    "rate": {
        "periods": [{"valid_from": "2022-01-01", "valid_until": None, "value": "0.31"}]
    },
    "provenance": {"status": "missing"},
}

pytestmark = pytest.mark.census("informatica-pmi-unimatica")


@pytest.mark.parametrize(
    ("hours", "kind", "time", "field"),
    [
        pytest.param("0", "detached_overtime", "day", "hours", id="no-hours"),
        pytest.param("24.5", "detached_overtime", "day", "hours", id="over-a-day"),
        pytest.param("1", "overtime", "day", "kind", id="unknown-kind"),
        pytest.param("1", "detached_overtime", "evening", "time", id="unknown-time"),
    ],
)
def test_the_event_is_checked(hours: str, kind: str, time: str, field: str) -> None:
    """The hours of one day, a kind and a time of the enums."""
    with pytest.raises(InvalidInputError, match=f"SeparateWorkEvent.{field}"):
        SeparateWorkEvent(
            _DAY,
            Decimal(hours),
            kind,  # type: ignore[arg-type]
            time,  # type: ignore[arg-type]
        )


def test_the_clause_has_one_rate_for_a_kind_and_a_time() -> None:
    """The same kind at night is another rate; twice by day is an error."""
    night = SeparateWork.model_validate({"rates": [_RATE, {**_RATE, "time": "night"}]})
    found = night.rate_of(_DETACHED, SeparateWorkTime.NIGHT)

    assert found is not None
    assert (found.time, found.minimum_hours) == (SeparateWorkTime.NIGHT, None)
    assert night.rate_of(SeparateWorkKind.ON_CALL_REMOTE, SeparateWorkTime.DAY) is None
    with pytest.raises(ValidationError, match="one rate for a kind and a time"):
        SeparateWork.model_validate({"rates": [_RATE, _RATE]})


_SOURCE = SourceLocation(
    source_document=SourceDocument(
        document_id="separate-fixture",
        title="Synthetic separate work",
        kind=SourceKind.ALTRO,
    )
)
_PAYMENT = date(2026, 8, 10)
_CONTEXT = PolicyContext(year=2026, as_of=_PAYMENT)
_EVENT = SeparateWorkEvent(_DAY, Decimal(1), _DETACHED)


def _clause(
    start: date = date(2020, 1, 1), *, levels: tuple[str, ...] | None = None
) -> SeparateWorkRate:
    period = ValidityPeriod(valid_from=start, valid_until=None, value=Decimal(20))
    return SeparateWorkRate(
        kind=_DETACHED,
        time=SeparateWorkTime.DAY,
        rate=TimeSeries(periods=(period,)),
        fixed_per_hour=True,
        minimum_amount=Decimal(50),
        levels=levels,
        provenance=RuleProvenance(status=ProvenanceStatus.DERIVED, location=_SOURCE),
    )


def _terms(clause: SeparateWorkRate | None = None) -> HourlyTerms:
    ccnl = load_ccnl(_ID)
    if clause is not None:
        rules = ccnl.work_rules
        assert rules is not None
        work = rules.model_copy(update={"separate_work": SeparateWork(rates=(clause,))})
        ccnl = ccnl.model_copy(update={"work_rules": work})
    return HourlyTerms(
        ccnl=ccnl,
        chain=MonthlyPayChain(
            base=Decimal("1691.69"), seniority=Decimal(0), allowances=()
        ),
        level_code="5",
        ruleset="sample",
    )


def _ctx(
    hourly: HourlyTerms, resolver: PolicyResolver | None = None
) -> _EventHandlerCtx:
    return _EventHandlerCtx(
        evt_id="separate",
        cp=CompetencePeriod(year=2026, month=7),
        payment_date=_PAYMENT,
        resolver=resolver or bundled_policies(),
        context=_CONTEXT,
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=Decimal(0),
        cumulative_taxed=Decimal(0),
        hourly=hourly,
    )


@pytest.mark.parametrize(
    ("hourly", "amount", "hours_paid", "base", "rate", "minimum_amount"),
    [
        pytest.param(
            _terms(_clause(levels=("5",))),
            "50.00",
            "1",
            "20",
            "0",
            "50",
            id="cash-floor",
        ),
        pytest.param(_terms(), "26.23", "2", "10.01", "0.31", None, id="hours-floor"),
    ],
)
def test_separate_pay_applies_and_records_the_clause_minimum(
    hourly: HourlyTerms,
    amount: str,
    hours_paid: str,
    base: str,
    rate: str,
    minimum_amount: str | None,
) -> None:
    """One hour at 20 earns 50 with the cash floor.

    With the two-hour floor and 31% premium, 2 * (1691.69 / 169) * 1.31
    rounds to 26.23.
    """
    effect = _handle_separate_work(_EVENT, _ctx(hourly))

    (item,) = effect.items
    (decision,) = effect.decisions
    assert (item.quantity, item.amount) == (Decimal(hours_paid), Decimal(amount))
    assert decision.amount == Decimal(amount)
    assert decision.rule == "sample:work_rules.separate_work"
    assert decision.status is CalculationStatus.FINAL
    expected_inputs = {
        "hours_worked": Decimal(1),
        "hours_paid": Decimal(hours_paid),
        "hourly_base": Decimal(base),
        "rate": Decimal(rate),
    }
    if minimum_amount is not None:
        expected_inputs["minimum_amount"] = Decimal(minimum_amount)
    assert dict(decision.inputs) == expected_inputs
    if minimum_amount is not None:
        assert decision.source == _SOURCE
    else:
        assert decision.source is not None
        assert decision.source.page == "12"


def test_separate_pay_posts_cash_against_the_earning_and_its_policy() -> None:
    """The cash entry links the 50.00 floor to its earning and overtime policy."""
    effect = _handle_separate_work(_EVENT, _ctx(_terms(_clause())))

    (item,) = effect.items
    (intent,) = effect.intents
    assert item.item_id == "separate_detached_overtime"
    assert (item.competence_period, item.payment_date) == (
        CompetencePeriod(year=2026, month=7),
        _PAYMENT,
    )
    assert intent.entry_id == "cash_separate_detached_overtime"
    assert intent.source_item_id == item.item_id
    assert intent.pay_item_kind == "overtime_earning"
    assert intent.account is AccountKind.CASH_EARNINGS
    assert intent.amount == Decimal("50.00")
    assert intent.policy_decision_id == "it/earning/supplement"


@pytest.mark.parametrize(
    ("tax", "contribution", "tfr", "inps", "irpef", "accrual"),
    [
        pytest.param(
            "ordinary", "included", "special", 50, 50, 0, id="ordinary-overtime"
        ),
        pytest.param("exempt", "excluded", "included", 0, 0, 50, id="tfr-only"),
        pytest.param("exempt", "included", "special", 50, 0, 0, id="inps-only"),
    ],
)
def test_separate_pay_enters_only_the_bases_selected_by_policy(
    tax: str, contribution: str, tfr: str, inps: int, irpef: int, accrual: int
) -> None:
    """Each axis independently adds the paid minimum or leaves the base unchanged."""
    resolver = PolicyResolver([
        _Rule(
            policy_id="separate-pay-fixture",
            policy_version="1",
            kinds=("overtime_earning",),
            effective_from=date(2020, 1, 1),
            effective_until=None,
            tax=tax,
            contribution=contribution,
            tfr=tfr,
            cost="employee_cash",
            legal_basis="Synthetic separate-work policy",
        )
    ])

    effect = _handle_separate_work(_EVENT, _ctx(_terms(_clause()), resolver))

    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == (
        Decimal(inps),
        Decimal(irpef),
        Decimal(accrual),
    )


@pytest.mark.parametrize(
    ("hourly", "message", "ruleset"),
    [
        pytest.param(
            HourlyTerms(ruleset="sample"), "sets no pay", "sample", id="no-ccnl"
        ),
        pytest.param(
            _terms(_clause(levels=("4",))), "sets no pay", "sample", id="other-level"
        ),
        pytest.param(
            _terms(_clause(date(2027, 1, 1))),
            "no overtime value",
            "sample",
            id="before-rate",
        ),
        pytest.param(
            replace(_terms(), chain=None), "no verified hourly base", None, id="no-base"
        ),
    ],
)
def test_missing_separate_work_terms_report_the_event_date_and_feature(
    hourly: HourlyTerms, message: str, ruleset: str | None
) -> None:
    """Do not pay when the worker is ineligible or the event cannot be priced."""
    with pytest.raises(MissingRuleError, match=message) as raised:
        _handle_separate_work(_EVENT, _ctx(hourly))

    assert (raised.value.as_of, raised.value.feature) == (_DAY, "overtime")
    if ruleset is not None:
        assert raised.value.ruleset == ruleset
