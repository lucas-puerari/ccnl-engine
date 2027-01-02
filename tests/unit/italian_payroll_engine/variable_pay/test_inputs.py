"""Checks for rejected renewal dates on non-renewal bonuses."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.inputs import (
    BilateralFundEvent,
    BonusEvent,
    FringeEvent,
    WelfareEvent,
)


@pytest.mark.parametrize(
    ("event_type", "values", "field", "feature"),
    [
        (BonusEvent, {"event_date": None}, "BonusEvent.event_date", "bonus"),
        (BonusEvent, {"amount": Decimal(-1)}, "BonusEvent.amount", "bonus"),
        (FringeEvent, {"amount": Decimal(-1)}, "FringeEvent.amount", "fringe"),
        (WelfareEvent, {"amount": Decimal(-1)}, "WelfareEvent.amount", "welfare"),
        (BonusEvent, {"project_pay": 1}, "BonusEvent.project_pay", "bonus"),
        (BonusEvent, {"kind": "other"}, "BonusEvent.kind", "bonus"),
        (BonusEvent, {"tfr_relevant": 1}, "BonusEvent.tfr_relevant", "bonus"),
        (
            BonusEvent,
            {"kind": "commission", "tfr_relevant": True},
            "BonusEvent.tfr_relevant",
            "bonus",
        ),
        (
            BonusEvent,
            {"project_pay": True, "positive_rating_mean": Decimal(1)},
            "BonusEvent.positive_rating_mean",
            "bonus",
        ),
        (
            BonusEvent,
            {"kind": "contract_renewal", "agreement_signed_on": "2026-01-01"},
            "BonusEvent.agreement_signed_on",
            "bonus",
        ),
        (
            BonusEvent,
            {"positive_rating_mean": Decimal(-1)},
            "BonusEvent.positive_rating_mean",
            "bonus",
        ),
        (
            BonusEvent,
            {"local_rating_premium": Decimal(-1)},
            "BonusEvent.local_rating_premium",
            "bonus",
        ),
        (
            BonusEvent,
            {"local_rating_premium": Decimal(1)},
            "BonusEvent.positive_rating_mean",
            "bonus",
        ),
        (
            BonusEvent,
            {"support_contributions_due": True},
            "BonusEvent.support_contributions_due",
            "bonus",
        ),
        (
            BonusEvent,
            {"kind": "bilateral_income_support", "support_contributions_due": 1},
            "BonusEvent.support_contributions_due",
            "bonus",
        ),
        (
            BilateralFundEvent,
            {"lost_wages": Decimal(-1)},
            "BilateralFundEvent.lost_wages",
            "bilateral_fund",
        ),
        (
            BilateralFundEvent,
            {"lost_wages": Decimal(1), "employer_amount": Decimal(1)},
            "BilateralFundEvent.employer_amount",
            "bilateral_fund",
        ),
        (
            BilateralFundEvent,
            {"event_date": None},
            "BilateralFundEvent.event_date",
            "bilateral_fund",
        ),
        (
            BilateralFundEvent,
            {"employer_amount": Decimal(-1)},
            "BilateralFundEvent.employer_amount",
            "bilateral_fund",
        ),
        (
            BilateralFundEvent,
            {"fund": "Invalid"},
            "BilateralFundEvent.fund",
            "bilateral_fund",
        ),
    ],
)
def test_invalid_events_report_field_and_feature(
    event_type: type[Any], values: dict[str, Any], field: str, feature: str
) -> None:
    """Invalid event values identify the rejected field and its feature."""
    defaults: dict[str, Any] = {"event_date": date(2026, 3, 10)}
    if event_type is BilateralFundEvent:
        defaults.update(employee_amount=Decimal(0), employer_amount=Decimal(0))
    else:
        defaults["amount"] = Decimal(0)
    defaults.update(values)
    with pytest.raises(InvalidInputError) as caught:
        event_type(**defaults)
    assert caught.value.field == field
    assert caught.value.feature == feature
    messages = {
        "local_rating_premium": (
            "A local rating premium needs the mean award for positive ratings"
        ),
        "support_contributions_due": (
            "state the contribution treatment only for bilateral income support"
        ),
        "positive_rating_mean": (
            "A rating premium applies to an ordinary non-project bonus only"
        ),
        "tfr_relevant": (
            "BonusEvent.tfr_relevant applies only to the kinds 'bonus' and "
            "'productivity_bonus'; got kind='commission'"
        ),
    }
    if values == {"local_rating_premium": Decimal(1)}:
        assert caught.value.args[0] == messages["local_rating_premium"]
    elif values == {"support_contributions_due": True}:
        assert caught.value.args[0] == messages["support_contributions_due"]
    elif values == {"project_pay": True, "positive_rating_mean": Decimal(1)}:
        assert caught.value.args[0] == messages["positive_rating_mean"]
    elif values == {"kind": "commission", "tfr_relevant": True}:
        assert caught.value.args[0] == messages["tfr_relevant"]


@pytest.mark.parametrize("fund", [None, "sanedil"])
def test_bilateral_event_accepts_optional_fund(fund: str | None) -> None:
    """A fund may be omitted or supplied as a lower snake case code."""
    event = BilateralFundEvent(date(2026, 3, 10), Decimal(0), Decimal(0), fund=fund)
    assert event.fund == fund


def test_nonrenewal_signing_date_reports_rejected_field() -> None:
    """The error identifies the date rather than rejecting the whole input."""
    with pytest.raises(InvalidInputError) as caught:
        BonusEvent(date(2026, 3, 10), Decimal(25), agreement_signed_on=date(2026, 1, 1))
    assert caught.value.field == "BonusEvent.agreement_signed_on"


def test_nonrenewal_signing_date_reports_bonus_feature() -> None:
    """The structured error identifies the bonus feature."""
    with pytest.raises(InvalidInputError) as caught:
        BonusEvent(date(2026, 3, 10), Decimal(25), agreement_signed_on=date(2026, 1, 1))
    assert caught.value.feature == "bonus"


def test_nonrenewal_signing_date_explains_the_rule() -> None:
    """The diagnostic explains why a signing date is not accepted."""
    with pytest.raises(InvalidInputError) as caught:
        BonusEvent(date(2026, 3, 10), Decimal(25), agreement_signed_on=date(2026, 1, 1))
    assert caught.value.args[0] == (
        "BonusEvent.agreement_signed_on applies only to "
        "kind='contract_renewal'; got kind='bonus'"
    )
