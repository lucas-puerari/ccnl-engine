"""Direct checks of wage support limits, claim validation and posting."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.support.inputs import wage_support_errors
from italian_payroll_engine.absence.insured.support.rules import support_pay
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import WageSupportEvent
from italian_payroll_engine.types import present

_CLAIM = WageSupportEvent(
    date(2026, 3, 10),
    Decimal(80),
    Decimal(160),
    Decimal(3300),
    Decimal(20),
    Decimal(1600),
)


def test_monthly_claims_cannot_reuse_the_ceiling() -> None:
    """One claim is valid; two must be aggregated before calculation."""
    assert wage_support_errors([object(), _CLAIM]) == ()
    assert wage_support_errors([_CLAIM, _CLAIM])


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("event_date", "2026-03-10"),
        ("scheduled_hours", Decimal(0)),
        ("reference_monthly_pay", Decimal(0)),
        ("hours", Decimal(161)),
        ("deduction", Decimal("-0.01")),
    ],
)
def test_claim_rejection_names_the_correct_field(field: str, value: object) -> None:
    """Covered hours cannot exceed scheduled hours; deductions cannot be negative."""
    changes: dict[str, Any] = {field: value}
    with pytest.raises(InvalidInputError) as rejected:
        replace(_CLAIM, **changes)
    assert (rejected.value.field, rejected.value.feature) == (
        f"WageSupportEvent.{field}",
        "wage_support",
    )


def test_a_claim_can_cover_all_scheduled_hours_without_a_deduction() -> None:
    """A claim may cover 160 of 160 hours already left out of ordinary pay."""
    claim = replace(_CLAIM, hours=Decimal(160), deduction=Decimal(0))
    assert (claim.hours, claim.deduction) == (Decimal(160), Decimal(0))


@pytest.mark.parametrize(("rate", "advance"), [("0.6", "576"), ("0.9", "720")])
def test_uncapped_support_selects_the_higher_net_comparator(
    rate: str, advance: str
) -> None:
    """EUR 800 lost: the comparator pays 80% less 10%, the fund has no reduction."""
    work = present(load_ccnl("bancari-abi").work_rules)
    terms = present(present(work.insured_absence).wage_support)
    claim = replace(_CLAIM, reference_hourly_pay=Decimal(10))
    limits = present(terms.limits_at(claim.event_date))
    general = load_insured_absence_rates().wage_guarantee.model_copy(
        update={
            "rate": Decimal("0.8"),
            "worker_share": Decimal("0.1"),
        }
    )
    assert support_pay(claim, Decimal(rate), limits, general) == Decimal(advance)
