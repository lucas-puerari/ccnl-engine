"""Standby pay (reperibilità) at the CCNL rates of the worker's level.

Federmeccanica, Sez. Quarta Titolo III art. 6 and the IPCA verbali of 12 June
2025 and 16 June 2026 (rates read on the signed page images): from 1 June
2026 a C3 worker earns 7.00 for 16 hours on a working day, 10.98 for 24 hours
on a rest day, 45.98 a week of 6 days; the hourly rate is 7.00 / 16; 5.00
for each call with an intervention; no TFR (art. 2120 c. 2 c.c.).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.agreement.validity.rules import (
    SeriesGapError,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.facade import StandbyEvent, StandbyKind
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import CompetencePeriod, StandbyEarning
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import (
    bundled_policies,
)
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
from italian_payroll_engine.working_time.standby.handlers import (
    StandbyTerms,
    _handle_standby,
)
from italian_payroll_engine.working_time.standby.models import (
    StandbyBand,
    StandbyManagers,
    StandbyRates,
    StandbyRules,
)

_METAL = "metalmeccanico-federmeccanica"
_DAY = date(2026, 7, 1)
_BEFORE = date(2026, 6, 30)
_SOURCE = SourceLocation(
    source_document=SourceDocument(
        document_id="standby-fixture",
        title="Synthetic standby rule",
        kind=SourceKind.ALTRO,
    )
)


def _constant(value: str) -> TimeSeries:
    return TimeSeries(
        periods=(
            ValidityPeriod(valid_from=_DAY, valid_until=None, value=Decimal(value)),
        )
    )


def _band() -> StandbyBand:
    rate = _constant("5.005")
    return StandbyBand(
        levels=("A",),
        rates=StandbyRates(
            worked_day=rate,
            rest_day=rate,
            holiday=rate,
            week=rate,
            week_holiday=rate,
            week_holiday_rest_day=rate,
        ),
    )


@pytest.mark.parametrize(
    ("kind", "calls", "scenario", "rate", "fee", "gross"),
    [
        # Round 3 x 5.005 and 2 x 2.003 separately: 15.02 + 4.01.
        (StandbyKind.REST_DAY, 2, "unreported", "5.005", "2.003", "19.03"),
        # Two hours of travel at 10 x 85% add 17.00.
        (StandbyKind.REST_DAY, 2, "travel", "5.005", "2.003", "36.03"),
        (StandbyKind.NIGHT, 0, "flat", "7.25", "0", "21.75"),
        (StandbyKind.HOURS, 0, "turn", "5", "0", "15.00"),
        (StandbyKind.HOURS, 0, "short_day_turn", "5", "0", "7.50"),
        (StandbyKind.HOURS, 0, "manager", "5", "0", "0"),
        (StandbyKind.NIGHT, 0, "flat_gap", "0", "0", "0"),
        (StandbyKind.HOURS, 0, "turn_gap", "0", "0", "0"),
        (StandbyKind.REST_DAY, 0, "band_gap", "0", "0", "0"),
    ],
)
def test_standby_handler_record(
    kind: StandbyKind,
    calls: int,
    scenario: str,
    rate: str,
    fee: str,
    gross: str,
) -> None:
    """Cash, tax bases, TFR, decision and issues agree with the paid event."""
    tfr = scenario in {
        "flat",
        "flat_gap",
        "turn",
        "short_day_turn",
        "turn_gap",
        "manager",
    }
    rules = StandbyRules(
        bands=(_band(),),
        call_fee=_constant("2.003"),
        in_tfr_base=tfr,
        turn_rate=_constant("30") if tfr else None,
        turn_hours=Decimal(6),
        minimum_turn_hours=Decimal(2),
        travel_share=Decimal("0.85"),
        night_rate=_constant("7.25"),
        managers=StandbyManagers(role="manager", levels=("A",)),
        provenance=RuleProvenance(status=ProvenanceStatus.DERIVED, location=_SOURCE),
    )
    hourly = Mock(spec=HourlyTerms, level_code="A", ruleset="sample")
    hourly.roles = frozenset({"manager"} if scenario == "manager" else ())
    hourly.turn_hours_share = (
        Decimal("0.5") if scenario == "short_day_turn" else Decimal(1)
    )
    hourly.base.return_value = Mock(rate=Decimal(10))
    payment = date(2026, 8, 4)
    period = CompetencePeriod(year=2026, month=7)
    ctx = _EventHandlerCtx(
        evt_id="standby_sample",
        cp=period,
        payment_date=payment,
        resolver=bundled_policies(),
        context=PolicyContext(year=2026, as_of=payment),
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=Decimal(0),
        cumulative_taxed=Decimal(0),
        standby=StandbyTerms(rules, "A", "sample", "v2"),
        hourly=hourly,
    )
    day = _BEFORE if scenario.endswith("_gap") else _DAY
    hours = Decimal(2) if scenario == "travel" else None
    event = StandbyEvent(day, kind, Decimal(3), calls, hours)
    if scenario == "manager" or day == _BEFORE:
        with pytest.raises(MissingRuleError) as raised:
            _handle_standby(event, ctx)
        assert (raised.value.as_of, raised.value.feature, raised.value.ruleset) == (
            day,
            "standby",
            "sample",
        )
        return
    effect = _handle_standby(event, ctx)
    if hours is not None:
        hourly.base.assert_called_once_with(day, "StandbyEvent.travel_hours", "standby")
    amount = Decimal(gross)
    assert effect.items == [
        StandbyEarning(
            item_id="standby_sample",
            competence_period=period,
            payment_date=payment,
            quantity=Decimal(3),
            amount=amount,
        )
    ]
    assert effect.intents == [
        PostingIntent(
            entry_id="cash_standby_sample",
            source_item_id="standby_sample",
            pay_item_kind="standby_earning",
            account=AccountKind.CASH_EARNINGS,
            amount=amount,
            policy_decision_id="it/earning/standby",
        )
    ]
    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == (
        amount,
        amount,
        amount if tfr else Decimal(0),
    )
    (decision,) = effect.decisions
    assert (decision.capability, decision.status, decision.reason_code) == (
        "standby",
        CalculationStatus.FINAL,
        "ccnl_standby_rate_applied",
    )
    assert (decision.rule, decision.rule_version, decision.amount, decision.source) == (
        "sample",
        "v2",
        amount,
        None if kind is StandbyKind.NIGHT else _SOURCE,
    )
    assert decision.inputs == {
        "level_code": "A",
        "kind": kind.value,
        "quantity": Decimal(3),
        "rate": Decimal(rate),
        "calls": str(calls),
        "call_fee": Decimal(fee),
        "travel_pay": Decimal(17 if hours else 0),
        "in_tfr_base": "true" if tfr else "false",
    }
    assert [issue.code for issue in effect.issues] == (
        ["standby_travel_hours_unknown"] if scenario == "unreported" else []
    )


def test_rates_before_june_2025_are_a_declared_gap() -> None:
    """The 2021 table and the 2022-2024 updates are not extracted: a gap."""
    work = load_ccnl(_METAL).work_rules
    assert work is not None
    assert work.standby_rules is not None
    series = work.standby_rules.bands[0].rates.week
    with pytest.raises(SeriesGapError):
        series.value_at(date(2024, 7, 1))


@pytest.mark.parametrize(
    ("kwargs", "field"),
    [
        ({"quantity": Decimal(0)}, "quantity"),
        ({"calls": -1}, "calls"),
        ({"kind": "monthly"}, "kind"),
    ],
)
def test_invalid_events_are_rejected(kwargs: dict[str, object], field: str) -> None:
    """Quantity above 0, calls at least 0, a known unit."""
    fields: dict[str, object] = {
        "event_date": date(2026, 7, 3),
        "kind": StandbyKind.WEEK,
        "quantity": Decimal(1),
    }
    fields.update(kwargs)
    with pytest.raises(InvalidInputError, match=field):
        StandbyEvent(**fields)  # type: ignore[arg-type]
