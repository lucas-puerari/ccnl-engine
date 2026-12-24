"""Who pays the INAIL indemnity: the employer, INAIL, or each a part."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.absence.insured.injury_models import InjuryRules
from ccnl_engine.absence.insured.payer.rules import (
    advance_line,
    advanced_amount,
    advanced_part,
    employer_advances,
    payer_inputs,
)
from ccnl_engine.absence.insured.rules import InsuredPay
from ccnl_engine.catalog.loaders import load_ccnl

if TYPE_CHECKING:
    from ccnl_engine.absence.insured.services import InsuredTerms

_ON = date(2026, 1, 9)
_TEN = Decimal("10.004")
_THREE_DAYS = {_ON + timedelta(days=n): _TEN for n in (89, 90, 91)}


def _rules(**changes: object) -> InjuryRules:
    work = load_ccnl("metalmeccanico-confimi-pmi").work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert work.insured_absence.injury is not None
    return InjuryRules.model_validate({
        **work.insured_absence.injury.model_dump(),
        "seniority_bands": (),
        "integration_bands": (
            {"day_from": 1, "rate": "1"},
            {"day_from": 91, "rate": "0"},
        ),
        **changes,
    })


def _pay(part: str | None) -> InsuredPay:
    return InsuredPay(
        Decimal(1),
        Decimal(50),
        Decimal(30),
        3,
        advanced_part=None if part is None else Decimal(part),
    )


def test_the_advance_ends_with_the_treatment() -> None:
    """The 89th and 90th days of three: 20.008, to cents."""
    assert str(advanced_part(_rules(), _ON, _THREE_DAYS)) == "20.01"
    after = {_ON + timedelta(days=91): _TEN}
    assert advanced_part(_rules(), _ON, after) == 0


def test_the_advance_is_whole_where_nothing_ends_it() -> None:
    """No clause, a clause carrying it on, a treatment not ended."""
    assert advanced_part(None, _ON, _THREE_DAYS) is None
    carried = _rules(advanced_to_recovery=True)
    assert advanced_part(carried, _ON, _THREE_DAYS) is None
    assert advanced_part(_rules(), _ON, {_ON + timedelta(days=90): _TEN}) is None


@pytest.mark.parametrize(
    ("rules", "days"),
    [(None, 3), (_rules(), 2), (_rules(advanced_to_recovery=True), 3)],
    ids=["no-clause", "ended", "carried-on"],
)
def test_the_line_holds_the_days_the_advance_reaches(
    rules: InjuryRules | None, days: int
) -> None:
    """Three days of INAIL to the 91st after the injury."""
    last = _ON + timedelta(days=91)
    line = advance_line(rules, _ON, last, _pay("20"), advanced=True)
    assert line == ("inail", Decimal(20), "work_injury_item", Decimal(days))


@pytest.mark.parametrize(
    ("part", "advanced", "amount"),
    [("24", True, 24), ("24", False, 0), (None, True, 30), (None, False, 0)],
)
def test_the_employer_pays_what_it_advances(
    part: str | None, *, advanced: bool, amount: int
) -> None:
    """The part, the whole or nothing of an indemnity of 30."""
    assert advanced_amount(_pay(part), advanced=advanced) == Decimal(amount)


def test_the_decision_tells_what_the_insurer_pays() -> None:
    """24 of 30 advanced: 6 from the insurer; otherwise the payer alone."""
    assert payer_inputs(_pay("24"), advanced=True) == {
        "indemnity_advanced": "yes",
        "indemnity_advanced_amount": Decimal(24),
        "indemnity_paid_by_insurer": Decimal(6),
    }
    assert payer_inputs(_pay(None), advanced=True) == {"indemnity_advanced": "yes"}
    assert payer_inputs(_pay("24"), advanced=False) == {"indemnity_advanced": "no"}
    assert payer_inputs(_pay("0"), advanced=True) == {"indemnity_advanced": "no"}


@pytest.mark.parametrize(
    ("changes", "permanent", "advances"),
    [
        ({}, False, True),
        ({"advanced_permanent_only": True}, False, False),
        ({"advanced_permanent_only": True}, True, True),
        ({"advanced": False}, True, False),
    ],
)
def test_the_contract_decides_the_advance(
    changes: dict[str, object], *, permanent: bool, advances: bool
) -> None:
    """A clause can advance it to the permanent workers alone."""
    terms = cast("InsuredTerms", SimpleNamespace(permanent=permanent))
    assert employer_advances(_rules(**changes), terms) is advances


def test_the_law_advances_nothing() -> None:
    """Without a clause INAIL pays the worker."""
    terms = cast("InsuredTerms", SimpleNamespace(permanent=True))
    assert employer_advances(None, terms) is False
