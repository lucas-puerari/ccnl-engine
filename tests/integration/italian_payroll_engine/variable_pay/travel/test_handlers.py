"""Travel allowance: exempt up to the daily cap of art. 51 c. 5 TUIR.

The caps are the lire amounts of art. 51 c. 5 converted at 1,936.27 lire per
euro: 90,000 lire (46.48) a day in Italy, 150,000 (77.47) abroad, reduced by
one third (60,000 / 100,000 lire: 30.99 / 51.65) when meals or lodging are
reimbursed or provided, by two thirds (30,000 / 50,000 lire: 15.49 / 25.82)
when both are.  Within the comune the allowance is income in full.  The INPS
base follows the same rule (art. 12 c. 2 L. 153/1969).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import BonusEvent, TravelAllowanceEvent
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.reconciliation.validators import reconcile
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 3, 10)


def _trip(**changes: object) -> TravelAllowanceEvent:
    fields: dict[str, object] = {
        "event_date": _DAY,
        "days": 3,
        "daily_amount": Decimal("60.00"),
        "outside_municipality": True,
        "tfr_base": "none",
        "meals_lodging": "none",
    }
    fields.update(changes)
    return TravelAllowanceEvent(**fields)  # type: ignore[arg-type]


def _run(
    *events: object,
    ccnl: tuple[str, str] = ("metalmeccanico-federmeccanica", "C3"),
) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 28),
            ccnl_id=ccnl[0],
            level_code=ccnl[1],
            opening_state=PeriodState.zero(),
            events=tuple(events),  # type: ignore[arg-type]
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


#: A CCNL without travel allowance amounts or TFR rule.
_NO_RULE = ("cooperative-sociali", "A1")


def _account(result: PeriodResult, account: AccountKind) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account == account), Decimal(0)
    )


def test_the_whole_allowance_is_paid_and_only_the_excess_is_income() -> None:
    """180.00 paid in cash; 40.56 above the cap is income like a bonus of 40.56.

    The INPS contributions and the taxable income grow as with a 40.56
    contract renewal increment (pay of the period, ordinary IRPEF).
    """
    base = _run()
    trip = _run(_trip())
    same = _run(BonusEvent(_DAY, Decimal("40.56"), kind="contract_renewal"))

    paid = _account(trip, AccountKind.CASH_EARNINGS) - _account(
        base, AccountKind.CASH_EARNINGS
    )
    assert paid == Decimal("180.00")
    assert _account(trip, AccountKind.EMPLOYEE_CONTRIBUTIONS) == _account(
        same, AccountKind.EMPLOYEE_CONTRIBUTIONS
    )
    assert (
        trip.closing_state.cash.earnings.taxable
        == same.closing_state.cash.earnings.taxable
    )
    (caller, decision) = sorted(
        (d for d in trip.decisions if d.capability == "travel_allowance"),
        key=lambda d: d.origin,
    )
    assert caller.reason_code == "caller_supplied_amount"
    assert decision.amount == Decimal("40.56")
    assert decision.inputs["daily_cap"] == Decimal("46.48")
    assert decision.rule == "tax/variable-pay-rules/2026"
    assert reconcile(trip, PeriodState.zero()).ok


def test_the_tfr_base_follows_the_event() -> None:
    """The CCNL decides whether the allowance enters the TFR base."""
    out = _run(_trip())
    included = _run(_trip(tfr_base="whole"))

    assert _account(included, AccountKind.TFR_ACCRUAL) > _account(
        out, AccountKind.TFR_ACCRUAL
    )


_DRIVER = "logistica-trasporto-confetra-viaggiante"


def _driver(*events: object) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 28),
            ccnl_id=_DRIVER,
            level_code="B3",
            opening_state=PeriodState.zero(),
            events=tuple(events),  # type: ignore[arg-type]
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _ccnl_trip(**changes: object) -> TravelAllowanceEvent:
    fields: dict[str, object] = {
        "event_date": _DAY,
        "days": 2,
        "outside_municipality": True,
        "meals_lodging": "none",
        "hours_away": Decimal(20),
        "night_overlap": False,
    }
    fields.update(changes)
    return TravelAllowanceEvent(**fields)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("hours", "abroad", "paid"),
    [
        (Decimal(20), False, "88.18"),  # 2 x 43.16 + 2 x 0.93 (art. 16)
        (Decimal(13), False, "70.04"),  # 2 x 35.02
        (Decimal(20), True, "126.84"),  # 2 x 62.49 + 2 x 0.93
        (Decimal(5), False, "0.00"),  # under 6 hours: none (art. 62 c. 8)
    ],
    ids=["18_24", "12_18", "abroad", "under_6"],
)
def test_logistica_amount_of_the_hours_away(
    hours: Decimal, abroad: bool, paid: str
) -> None:
    """Without daily_amount the CCNL span of the hours away is paid."""
    result = _driver(_ccnl_trip(hours_away=hours, abroad=abroad))
    amount = sum(
        (i.amount for i in result.pay_items if i.kind == "travel_allowance_item"),
        Decimal(0),
    )
    assert amount == Decimal(paid)


def test_logistica_tfr_takes_the_part_above_the_exemption() -> None:
    """Art. 62 c. 7: only the excess over 46.48 a day enters the TFR base."""
    result = _driver(_ccnl_trip())
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "travel_allowance" and d.inputs.get("tfr_base")
    )
    assert decision.inputs["tfr_base"] == "above_exempt"
    # 43.16 is under the cap: only the 2 x 0.93 of art. 16 is income.
    assert decision.amount == Decimal("1.86")


def test_without_ccnl_amounts_the_daily_amount_is_required() -> None:
    """A CCNL without amounts rejects an event without daily_amount."""
    with pytest.raises(MissingRuleError, match="travel allowance amounts"):
        _run(_ccnl_trip(tfr_base="none"), ccnl=_NO_RULE)


def test_without_ccnl_rule_the_tfr_base_is_required() -> None:
    """A CCNL without a TFR rule needs the event's tfr_base."""
    with pytest.raises(MissingRuleError, match="no TFR rule"):
        _run(_trip(tfr_base=None), ccnl=_NO_RULE)


def test_logistica_night_allowance_from_18_hours() -> None:
    """Art. 16: 0.93 for each day of 18 hours or more, income and TFR."""
    long_days = _driver(_ccnl_trip(hours_away=Decimal(20)))
    short_days = _driver(_ccnl_trip(hours_away=Decimal(13)))

    def night(result: PeriodResult) -> Decimal:
        (decision,) = (
            d
            for d in result.decisions
            if d.capability == "travel_allowance" and "night_allowance" in d.inputs
        )
        value = decision.inputs["night_allowance"]
        assert isinstance(value, Decimal)
        return value

    assert night(long_days) == Decimal("1.86")  # 2 x 0.93
    assert night(short_days) == Decimal("0.00")


def test_the_item_splits_the_exempt_and_the_taxable_part() -> None:
    """The item pays the whole allowance and states both parts."""
    result = _run(_trip())
    (item,) = (i for i in result.pay_items if i.kind == "travel_allowance_item")
    (entry,) = (e for e in result.ledger_entries if e.pay_item_id == item.item_id)

    assert (item.amount, item.quantity) == (Decimal("180.00"), Decimal(3))
    assert item.exempt_amount == Decimal("139.44")
    assert item.taxable_amount == Decimal("40.56")
    assert entry.account is AccountKind.CASH_EARNINGS
    assert entry.policy_decision_id == "it/earning/travel_allowance"


def _night_of(result: PeriodResult) -> Decimal:
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "travel_allowance" and "night_allowance" in d.inputs
    )
    value = decision.inputs["night_allowance"]
    assert isinstance(value, Decimal)
    return value


def test_the_night_allowance_starts_at_18_hours_included() -> None:
    """Art. 16: a day of exactly 18 hours away earns the night allowance."""
    assert _night_of(_driver(_ccnl_trip(hours_away=Decimal(18)))) == Decimal("1.86")
    assert _night_of(_driver(_ccnl_trip(hours_away=Decimal("17.5")))) == Decimal(0)


def test_the_night_allowance_enters_the_tfr_base() -> None:
    """With the allowance out of the TFR base, the night part still enters it."""
    base = _account(_driver(), AccountKind.TFR_ACCRUAL)
    night = _driver(_ccnl_trip(tfr_base="none"))
    day = _driver(_ccnl_trip(tfr_base="none", hours_away=Decimal(13)))

    assert _account(night, AccountKind.TFR_ACCRUAL) > base
    assert _account(day, AccountKind.TFR_ACCRUAL) == base


def test_a_stated_amount_without_hours_earns_no_night_allowance() -> None:
    """The night allowance needs the hours away; a stated amount does not."""
    result = _driver(_ccnl_trip(hours_away=None, daily_amount=Decimal("40.00")))

    assert _night_of(result) == Decimal(0)


def test_the_errors_name_the_feature_the_field_and_the_day() -> None:
    """A missing amount or TFR rule names what to state, for which feature."""
    with pytest.raises(MissingRuleError) as missing:
        _run(_ccnl_trip(tfr_base="none"), ccnl=_NO_RULE)
    with pytest.raises(MissingRuleError) as no_rule:
        _run(_trip(tfr_base=None), ccnl=_NO_RULE)

    assert missing.value.as_of == _DAY
    assert missing.value.feature == "travel_allowance"
    assert missing.value.ruleset is None
    assert missing.value.detail == (
        "the CCNL of the run has no travel allowance amounts: state daily_amount"
    )
    assert (no_rule.value.as_of, no_rule.value.feature) == (_DAY, "travel_allowance")
    assert no_rule.value.detail == (
        "the CCNL states no TFR rule for the allowance (art. 2120 c.c. leaves "
        "it to the CCNL)"
    )
    assert no_rule.value.remediation == "Pass TravelAllowanceEvent.tfr_base."
