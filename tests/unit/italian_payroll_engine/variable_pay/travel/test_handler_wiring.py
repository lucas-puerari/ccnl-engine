"""Travel pricing and posting inputs at the event handler seam."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod, TravelAllowanceItem
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from italian_payroll_engine.variable_pay.travel import handlers
from italian_payroll_engine.variable_pay.travel.handlers import (
    _daily_amount,
    _handle_travel_allowance,
)
from italian_payroll_engine.variable_pay.travel.inputs import DocumentedRefund
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.travel.agreed.models import AgreedDiaria
from italian_payroll_engine.working_time.travel.band.models import TravelAllowanceBand
from italian_payroll_engine.working_time.travel.hours.models import (
    TravelHourlyService,
)
from italian_payroll_engine.working_time.travel.mission.models import MissionDiaria
from italian_payroll_engine.working_time.travel.share.models import TravelDailyShare
from tests.unit.italian_payroll_engine.event.builders import event_context
from tests.unit.italian_payroll_engine.variable_pay.travel.test_handlers import (
    _DAY,
    _RULES,
    _ccnl_trip,
    _terms,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx


@pytest.mark.parametrize(
    ("whole_days", "overnight", "expected"),
    [(1, True, "0"), (2, True, "55"), (2, False, "14.39")],
)
def test_daily_amount_respects_short_missions_and_fixed_overnight_rate(
    whole_days: int, overnight: bool, expected: str
) -> None:
    """One day is excluded; otherwise €55 overnight or one third of €43.16."""
    terms = _terms(
        mission_days_from=2,
        mission_diaria=MissionDiaria(),
        overnight=TimeSeries(
            periods=(
                ValidityPeriod(valid_from=_DAY, valid_until=None, value=Decimal(55)),
            )
        ),
    )
    trip = _ccnl_trip(days=1, mission_days=whole_days, meals=1, overnight=overnight)
    assert _daily_amount(trip, terms) == Decimal(expected)


@pytest.mark.parametrize("mode", ["daily", "meal", "documented"])
def test_undefined_legacy_section_reports_the_event_day(mode: str) -> None:
    """All three travel pricing paths identify the event date of a missing rule."""
    terms = _terms(legacy_section=_terms().rules)
    event = _ccnl_trip()
    if mode == "meal":
        event = replace(event, eligible_meal_expenses=Decimal(27))
    elif mode == "documented":
        event = replace(
            event, documented_refund=DocumentedRefund("taxi", Decimal(31), Decimal(30))
        )
    price = (
        partial(_daily_amount, event, terms)
        if mode == "daily"
        else partial(_handle_travel_allowance, event, _handler_context(terms))
    )
    with pytest.raises(MissingRuleError) as error:
        price()
    assert (error.value.as_of, error.value.feature) == (_DAY, "travel_allowance")


def test_ordinary_mission_does_not_get_the_special_flat_allowance() -> None:
    """A documented-expense agreement pays no flat amount for an ordinary mission."""
    work = load_ccnl("sanita-aran").work_rules
    assert work is not None
    assert _daily_amount(
        _ccnl_trip(), TravelTerms(work.travel_allowance, "health")
    ) == Decimal(0)


def _handler_context(terms: TravelTerms) -> _EventHandlerCtx:
    """Provide policy, dates and terms for a single travel event.

    Returns:
        The inputs the handler reads directly.
    """
    payment = date(2026, 3, 28)
    opening = event_context(
        CompetencePeriod(year=2026, month=3),
        payment,
        bundled_policies(),
        PolicyContext(2026, payment),
        fringe_threshold_of(
            load_variable_pay_rules(2026).fringe_benefit, 2026, with_children=False
        ),
    )
    return replace(opening, evt_id="travel", ccnl_travel=terms, travel_allowance=_RULES)


def test_handler_keeps_travel_pay_receipts_tfr_and_wage_supplements(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """€48.16 daily plus €32 receipts, then €11 overtime and €7 host pay."""
    terms = _terms(night_allowance=None, tfr_base="travel_hours")
    event = _ccnl_trip()
    issue = CalculationIssue(
        "travel_pay_replaced",
        "Check existing travel pay.",
        CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
    monkeypatch.setattr(handlers, "travel_hours_pay", Mock(return_value=Decimal(5)))
    replaced = Mock(return_value=(issue,))
    receipts = Mock(return_value=(1, Decimal(32)))
    overtime = Mock(return_value=Decimal(11))
    supplement = Mock(return_value=Decimal(7))
    monkeypatch.setattr(handlers, "replaced_pay", replaced)
    monkeypatch.setattr(handlers, "monthly_receipts", receipts)
    monkeypatch.setattr(handlers, "trip_overtime", overtime)
    monkeypatch.setattr(handlers, "host_supplement", supplement)

    effect = _handle_travel_allowance(event, _handler_context(terms))

    replaced.assert_called_once_with(event, terms)
    receipts.assert_called_once_with(event, terms, Decimal("48.16"))
    overtime.assert_called_once_with(event, terms, Decimal("80.16"))
    supplement.assert_called_once_with(event, terms, Decimal("48.16"))
    assert effect.issues == [issue]
    (item,) = effect.items
    assert item.amount == Decimal("98.16")
    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == (
        Decimal("19.68"),
        Decimal("19.68"),
        Decimal(10),
    )
    (decision,) = effect.decisions
    assert (decision.inputs["receipt_days"], decision.inputs["daily_refund"]) == (
        "1",
        Decimal(32),
    )


def _series(value: str, begins: date = _DAY) -> TimeSeries:
    return TimeSeries(
        periods=(
            ValidityPeriod(valid_from=begins, valid_until=None, value=Decimal(value)),
        )
    )


def _hourly() -> HourlyTerms:
    return HourlyTerms(
        ccnl=load_ccnl("aziende-termali-federterme"),
        chain=MonthlyPayChain(Decimal("1733.30"), Decimal(0), ()),
        level_code="5",
    )


def test_day_and_night_allowance_keep_separate_bases_and_cash_policy() -> None:
    """Two €43.16 day rates are exempt; 2 x €0.93 nights are taxable and in TFR."""
    terms = _terms(tfr_base="whole")
    ctx = _handler_context(terms)
    effect = _handle_travel_allowance(_ccnl_trip(), ctx)
    (item,) = effect.items
    assert isinstance(item, TravelAllowanceItem)
    assert (item.amount, item.exempt_amount, item.taxable_amount) == (
        Decimal("88.18"),
        Decimal("86.32"),
        Decimal("1.86"),
    )
    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == (
        Decimal("1.86"),
        Decimal("1.86"),
        Decimal("88.18"),
    )
    (decision,) = effect.decisions
    assert decision.amount == Decimal("1.86")
    assert decision.inputs["tfr_base"] == "whole"
    assert decision.inputs["night_allowance"] == Decimal("1.86")
    (posting,) = effect.intents
    assert (posting.account, posting.source_item_id, posting.amount) == (
        AccountKind.CASH_EARNINGS,
        item.item_id,
        Decimal("88.18"),
    )
    assert posting.policy_decision_id == "it/earning/travel_allowance"


def test_wage_for_travel_hours_is_not_added_to_the_exempt_allowance() -> None:
    """€1,733.30/173.33 = €10/h; two lots of (1 + 2 x 0.5) hours pay €40 wage."""
    hourly = _hourly()
    bundled = present(present(hourly.ccnl).work_rules).travel_allowance
    assert bundled is not None
    terms = TravelTerms(
        bundled.model_copy(update={"bands": present(_terms().rules).bands}),
        "ccnl/aziende-termali-federterme",
        hourly=hourly,
    )
    event = _ccnl_trip(
        travel_hours=Decimal(3), travel_hours_at_work=Decimal(7), tfr_base="none"
    )
    effect = _handle_travel_allowance(event, _handler_context(terms))
    (item,) = effect.items
    assert isinstance(item, TravelAllowanceItem)
    assert (item.amount, item.exempt_amount, item.taxable_amount) == (
        Decimal("126.32"),
        Decimal("86.32"),
        Decimal(40),
    )


@pytest.mark.parametrize("absorbed", [False, True])
def test_unstated_hours_warn_only_when_not_absorbed(*, absorbed: bool) -> None:
    """The €43.16 diaria absorbs the hours only if the clause says so."""
    terms = _terms(
        night_allowance=None,
        travel_hours_share=Decimal("0.35"),
        travel_hours_absorbed=absorbed,
        tfr_base="none",
    )
    effect = _handle_travel_allowance(_ccnl_trip(), _handler_context(terms))
    assert effect.items[0].amount == Decimal("86.32")
    if absorbed:
        assert effect.issues == []
    else:
        (issue,) = effect.issues
        assert issue.code == "travel_hours_unstated"
        assert "35%" in issue.message
        assert "TravelAllowanceEvent.travel_hours" in issue.message
        assert not issue.blocks


def test_monthly_cap_leaves_only_one_day_of_a_two_day_mission() -> None:
    """The prior nine days leave one of ten payable, at €43.16."""
    prior, current = _ccnl_trip(days=9, event_date=date(2026, 3, 1)), _ccnl_trip()
    terms = replace(
        _terms(max_days_per_month=10, night_allowance=None, tfr_base="none"),
        events=(prior, current),
    )
    effect = _handle_travel_allowance(current, _handler_context(terms))
    assert effect.items[0].amount == Decimal("43.16")
    assert effect.decisions[0].inputs["days"] == "1"


def test_transfer_is_first_converted_to_its_contractual_days_and_amount() -> None:
    """Domestic work: 15 days at 20% x €1,500/30 = €10; half of €150 is exempt."""
    ccnl = load_ccnl("lavoro-domestico-non-convivente")
    terms = TravelTerms(
        present(ccnl.work_rules).travel_allowance,
        "ccnl/domestico",
        monthly_pay=Decimal(1500),
        hourly=HourlyTerms(ccnl=ccnl, level_code="BS"),
    )
    event = _ccnl_trip(days=16, relocation=True, tfr_base="none")
    effect = _handle_travel_allowance(event, _handler_context(terms))
    (item,) = effect.items
    assert isinstance(item, TravelAllowanceItem)
    assert (item.amount, item.exempt_amount, item.taxable_amount) == (
        Decimal(150),
        Decimal(75),
        Decimal(75),
    )


def test_untravelled_days_pay_two_fifths_of_the_agreed_daily_rate() -> None:
    """2 x €50 x 2/5 = €40, fully taxable inside the municipality."""
    clause = AgreedDiaria(
        levels=("5",),
        not_travelled_share=Decimal("0.4"),
        pay_share=Decimal("0.5"),
        provenance=RuleProvenance(status=ProvenanceStatus.ASSUMED),
    )
    terms = replace(
        _terms(agreed_diaria=clause, night_allowance=None), hourly=_hourly()
    )
    event = _ccnl_trip(
        outside_municipality=False,
        not_travelled=True,
        daily_amount=Decimal(50),
        tfr_base="none",
    )
    effect = _handle_travel_allowance(event, _handler_context(terms))
    assert effect.items[0].amount == effect.inps_delta == Decimal(40)
    assert effect.decisions[0].reason_code == "not_travelled"


def test_band_share_excludes_named_pay_before_adding_overnight_share() -> None:
    """(50% + 40%) x (€2,800 - €200)/26 = €90 for an overnight trip."""
    band = TravelAllowanceBand(hours_from=Decimal(0), italy=_series("0.50"))
    terms = replace(
        _terms(
            bands=(band,),
            bands_divisor=Decimal(26),
            bands_excluded=("EDR",),
            overnight_share=Decimal("0.4"),
        ),
        monthly_pay=Decimal(2800),
        pay_parts=(("EDR", Decimal(200)),),
    )
    assert _daily_amount(_ccnl_trip(overnight=True), terms) == Decimal(90)


@pytest.mark.parametrize("only_outside", [True, False])
@pytest.mark.parametrize("outside", [True, False])
def test_local_trip_obeys_the_municipality_rule(
    *, only_outside: bool, outside: bool
) -> None:
    """A local trip loses its €43.16 rate only under the restriction."""
    terms = _terms(outside_municipality_only=only_outside)
    expected = Decimal("43.16") if outside or not only_outside else Decimal(0)
    assert _daily_amount(_ccnl_trip(outside_municipality=outside), terms) == expected


def test_contract_without_travel_terms_cannot_supply_a_daily_amount() -> None:
    """Even a named agreement cannot derive a daily rate when it has no travel rule."""
    with pytest.raises(MissingRuleError) as caught:
        _daily_amount(_ccnl_trip(), TravelTerms(None, "ccnl/no-travel-clause"))
    assert caught.value.as_of == _DAY
    assert caught.value.detail == (
        "the CCNL of the run has no travel allowance amounts: state daily_amount"
    )


def test_unstated_subsector_is_reported_at_the_event_date() -> None:
    """A travel amount restricted by subsector needs that fact as of the trip."""
    with pytest.raises(MissingRuleError) as caught:
        _daily_amount(_ccnl_trip(), _terms(subsectors=("freight",)))
    assert caught.value.as_of == _DAY
    assert "EmployerProfile.subsector" in caught.value.detail


def test_hourly_daily_share_uses_the_trip_date_and_habitual_discount() -> None:
    """2 x (€1,733.30/173.33) x (1 - 25%) = €15 a day of habitual travel."""
    terms = replace(
        _terms(
            daily_share=TravelDailyShare(
                base="hourly",
                rate=Decimal(2),
                divisor=Decimal(1),
                day_trip_hour_rate=Decimal("0.5"),
                day_trip_hour_divisor=Decimal(1),
            ),
            habitual_discount=Decimal("0.25"),
        ),
        hourly=_hourly(),
    )
    assert _daily_amount(
        _ccnl_trip(habitual_travel=True, overnight=True), terms
    ) == Decimal(15)


def test_level_table_overrides_the_general_share_for_day_trips() -> None:
    """Unionchimica art. 37 sets €17.82 for level C on a day trip over 12h."""
    ccnl = load_ccnl("chimica-affini-pmi-unionchimica")
    terms = TravelTerms(
        present(ccnl.work_rules).travel_allowance,
        "ccnl/unionchimica",
        hourly=HourlyTerms(ccnl=ccnl, level_code="C"),
    )
    assert _daily_amount(_ccnl_trip(overnight=False), terms) == Decimal("17.82")


def test_unpriced_fixed_overnight_amount_reports_its_contract() -> None:
    """An overnight validity starting tomorrow cannot price today's event."""
    terms = _terms(overnight=_series("55", date(2026, 3, 11)))
    with pytest.raises(MissingRuleError) as caught:
        _daily_amount(_ccnl_trip(overnight=True), terms)
    assert (caught.value.ruleset, caught.value.feature, caught.value.as_of) == (
        terms.ruleset,
        "travel_allowance",
        _DAY,
    )


def test_a_service_paid_by_the_hour_replaces_the_band() -> None:
    """Thirty hours at 1.60 over two days, 24.00 each, where a band pays 35.00."""

    def series(amount: str) -> TimeSeries:
        return TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=_DAY, valid_until=None, value=Decimal(amount)
                ),
            )
        )

    terms = _terms(
        bands=(TravelAllowanceBand(hours_from=Decimal(0), italy=series("35.00")),),
        hourly_services={
            "away": TravelHourlyService(
                italy=series("1.60"),
                provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
            )
        },
    )
    hours = Decimal(30)

    away = _ccnl_trip(days=2, hourly_service="away", mission_hours=hours)
    assert _daily_amount(away, terms) == Decimal(24)
    assert _daily_amount(_ccnl_trip(days=2, hours_away=hours - 20), terms) == Decimal(
        35
    )
