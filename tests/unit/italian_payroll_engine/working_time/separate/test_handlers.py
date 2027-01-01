"""Hand oracle: the work apart from the normal hours, Informatica PMI (Unimatica).

Table of 1 January 2022, "straordinario non collegato con normale orario lavoro:
a) se diurno, con minimo di due ore di retribuzione 31%".  Level 5, July 2026,
no scatti: 2,065.18 / 169 = 12.22 an hour; one hour worked, two paid at 1.31:
32.02.  Occasional overtime stays out of the TFR base (art. 2120 c. 2 c.c.): the
accrual only loses the 0.50% of 32.02 (L. 297/1982), 0.16.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.events import (
    SeparateWorkEvent,
    SeparateWorkKind,
    SeparateWorkTime,
)
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext, TfrAxis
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
from italian_payroll_engine.working_time.separate.handlers import (
    _handle_separate_work,
    _hourly_terms,
    _rate,
)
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


def _clause(start: date = date(2020, 1, 1)) -> SeparateWorkRate:
    period = ValidityPeriod(valid_from=start, valid_until=None, value=Decimal(20))
    return SeparateWorkRate(
        kind=_DETACHED,
        time=SeparateWorkTime.DAY,
        rate=TimeSeries(periods=(period,)),
        fixed_per_hour=True,
        minimum_amount=Decimal(50),
        provenance=RuleProvenance(status=ProvenanceStatus.DERIVED, location=_SOURCE),
    )


def _terms() -> HourlyTerms:
    ccnl = load_ccnl(_ID)
    rules = ccnl.work_rules
    assert rules is not None
    work = rules.model_copy(update={"separate_work": SeparateWork(rates=(_clause(),))})
    return HourlyTerms(
        ccnl=ccnl.model_copy(update={"work_rules": work}), ruleset="sample"
    )


def _ctx(resolver: object = None) -> _EventHandlerCtx:
    return _EventHandlerCtx(
        evt_id="separate",
        cp=CompetencePeriod(year=2026, month=7),
        payment_date=_PAYMENT,
        resolver=resolver or bundled_policies(),  # type: ignore[arg-type]
        context=_CONTEXT,
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=Decimal(0),
        cumulative_taxed=Decimal(0),
        hourly=_terms(),
    )


def test_a_minimum_amount_is_paid_and_recorded() -> None:
    """One hour at 20.00 is below the 50.00 of each intervention."""
    effect = _handle_separate_work(_EVENT, _ctx())

    policy = bundled_policies().resolve("overtime_earning", _CONTEXT)
    assert policy is not None
    (intent,) = effect.intents
    (decision,) = effect.decisions
    assert intent.amount == Decimal("50.00")
    assert intent.policy_decision_id == policy.policy_id
    assert decision.rule == "sample:work_rules.separate_work"
    assert decision.inputs["minimum_amount"] == Decimal(50)


def test_a_policy_that_counts_it_for_the_tfr_adds_it_to_the_base() -> None:
    """The TFR base follows the treatment of the resolved policy."""
    policy = bundled_policies().resolve("overtime_earning", _CONTEXT)
    assert policy is not None
    counted = replace(policy, tfr=TfrAxis.INCLUDED)
    resolver = SimpleNamespace(resolve=lambda kind, context: counted)

    effect = _handle_separate_work(_EVENT, _ctx(resolver))

    assert effect.tfr_delta == Decimal("50.00")


def test_a_run_without_a_ccnl_has_no_separate_pay() -> None:
    """No work rules to read: the same rejection, with the ruleset of the run."""
    ctx = replace(_ctx(), hourly=HourlyTerms(ruleset="sample"))

    with pytest.raises(MissingRuleError, match="sets no pay") as raised:
        _rate(_EVENT, ctx)

    assert raised.value.ruleset == "sample"


def test_a_rate_read_before_it_starts_names_the_ccnl() -> None:
    """A rate in force from 2027 only."""
    with pytest.raises(MissingRuleError) as raised:
        _hourly_terms(_clause(date(2027, 1, 1)), _EVENT, _ctx())

    assert (raised.value.ruleset, raised.value.feature) == ("sample", "overtime")


def test_a_premium_without_an_hourly_base_is_an_overtime_rule_missing() -> None:
    """The run cannot derive the hour the premium is a share of."""
    clause = _clause().model_copy(update={"fixed_per_hour": False})
    ctx = replace(_ctx(), hourly=HourlyTerms())

    with pytest.raises(MissingRuleError, match="no verified hourly base") as raised:
        _hourly_terms(clause, _EVENT, ctx)

    assert (raised.value.as_of, raised.value.feature) == (_DAY, "overtime")
