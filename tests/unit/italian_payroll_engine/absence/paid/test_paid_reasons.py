"""Unionmeccanica-Confapi art. 58 bis: the child sickness days paid in part.

Eight hours at EUR 12.00 deduct 96.00; of reason child_sickness they
deduct 48.00 in March 2027 (50% paid); in December 2026, before the
clause, the full 96.00.  From 2028 the share is 80%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.paid.models import (
    AbsenceReason,
    PaidShare,
    paid_share,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod


def _paid() -> tuple[AbsenceReason, ...]:
    work = load_ccnl("metalmeccanico-confapi").work_rules
    assert work is not None
    assert work.absence_rules is not None
    return work.absence_rules.reasons


@pytest.mark.parametrize(
    ("reason", "day", "share"),
    [
        ("child_sickness", date(2026, 12, 31), None),
        ("child_sickness", date(2027, 1, 1), Decimal("0.5")),
        ("child_sickness", date(2027, 12, 31), Decimal("0.5")),
        ("child_sickness", date(2028, 1, 1), Decimal("0.8")),
        ("other", date(2028, 1, 1), None),
        (None, date(2028, 1, 1), None),
    ],
)
def test_the_share_of_the_day(
    reason: str | None, day: date, share: Decimal | None
) -> None:
    """50% in 2027, 80% from 2028, nothing before or for another reason."""
    found = paid_share(_paid(), reason, day)

    assert (None if found is None else (found.share, found.base)) == (
        None if share is None else (share, None)
    )


def test_the_reason_is_a_code() -> None:
    """A reason with capitals is rejected."""
    with pytest.raises(InvalidInputError, match="reason"):
        AbsenceEvent(date(2027, 3, 10), Decimal(8), reason="Child")


def test_the_shares_increase_in_date() -> None:
    """Two shares out of order are rejected."""
    data = _paid()[0].model_dump()
    data["shares"] = list(reversed(data["shares"]))
    with pytest.raises(ValidationError, match="increase in date"):
        AbsenceReason.model_validate(data)


@pytest.mark.parametrize(
    "limits",
    [{"categories": ("operaio",)}, {"longest_days": 1}],
    ids=["categories", "days"],
)
def test_the_limits_are_of_the_shares(limits: dict[str, object]) -> None:
    """Categories require shares; days also bound leave with suspended accrual."""
    data = {**_paid()[0].model_dump(), **limits}
    assert AbsenceReason.model_validate(data).shares

    unpaid = {**data, "shares": (), "suspends_accrual": True}
    if "categories" in limits:
        with pytest.raises(ValidationError, match="for a reason with shares"):
            AbsenceReason.model_validate(unpaid)
    else:
        bounded = AbsenceReason.model_validate(unpaid)
        assert bounded.suspends_accrual
        assert bounded.longest_days == 1
        with pytest.raises(
            ValidationError, match="requires paid leave or suspended accrual"
        ):
            AbsenceReason.model_validate({
                **unpaid,
                "suspends_accrual": False,
                "hourly_base": True,
            })


@pytest.mark.parametrize(
    "effects",
    [
        {"shares": []},
        {"hourly_base": True},
        {"shares": [], "hourly_base": True, "suspends_accrual": True},
    ],
    ids=["none", "shares-and-base", "accrual-and-base"],
)
def test_a_reason_has_one_effect(effects: dict[str, object]) -> None:
    """Shares, the accrual suspended, or the pay of the hourly base."""
    data = {**_paid()[0].model_dump(), **effects}

    with pytest.raises(ValidationError, match="one of the four"):
        AbsenceReason.model_validate(data)


def test_a_reason_of_the_hourly_base_alone_is_valid() -> None:
    """The strike of Comparto Sanità has no share of the pay."""
    data = {**_paid()[0].model_dump(), "shares": [], "hourly_base": True}

    assert AbsenceReason.model_validate(data).hourly_base


def test_the_service_is_asked_of_an_absence_paid_whole() -> None:
    """Sanità privata art. 34 n. 8: the other elements are paid, all of them."""
    day, tabellare = date(2026, 1, 1), HourlyBaseMethod.MINIMO_TABELLARE
    assert not PaidShare(valid_from=day, share=Decimal(1)).service_needed
    assert PaidShare(valid_from=day, share=Decimal(1), service_needed=True).share == 1
    for share, base in (("0.5", None), ("1", tabellare)):
        with pytest.raises(ValidationError, match="an absence otherwise paid whole"):
            PaidShare(
                valid_from=day, share=Decimal(share), base=base, service_needed=True
            )


def test_the_individual_codes_are_those_of_the_hourly_base() -> None:
    """It says nothing about a reason with shares."""
    data = _paid()[0].model_dump() | {"individual_codes": ()}
    with pytest.raises(ValidationError, match="individual_codes needs hourly_base"):
        AbsenceReason.model_validate(data)
