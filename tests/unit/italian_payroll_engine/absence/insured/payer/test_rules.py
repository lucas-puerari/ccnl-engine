"""Who pays the INAIL indemnity: the employer, INAIL, or each a part."""

from __future__ import annotations

import re
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine import Headcount
from italian_payroll_engine.absence.insured.injury.integration.rules import worker_rules
from italian_payroll_engine.absence.insured.injury.models import InjuryRules
from italian_payroll_engine.absence.insured.payer.models import InjuryAdvanceShare
from italian_payroll_engine.absence.insured.payer.rules import (
    advance_line,
    advanced_amount,
    advanced_part,
    employer_advances,
    payer_inputs,
)
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.services import InsuredTerms

_ON = date(2026, 1, 9)
_INJURY = date(2026, 1, 1)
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


def _clause(ccnl_id: str, **changes: object) -> InjuryRules:
    work = load_ccnl(ccnl_id).work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert work.insured_absence.injury is not None
    return InjuryRules.model_validate({
        **work.insured_absence.injury.model_dump(),
        **changes,
    })


def _terms(
    *,
    permanent: bool,
    apprentice: bool = False,
    employer: EmployerProfile | None = None,
) -> InsuredTerms:
    return cast(
        "InsuredTerms",
        SimpleNamespace(
            permanent=permanent,
            apprentice=apprentice,
            seniority=None,
            period=None,
            pay=None,
            employer=employer,
            category=None,
        ),
    )


def _pay(part: str | None) -> InsuredPay:
    return InsuredPay(
        Decimal(1),
        Decimal(50),
        Decimal(30),
        3,
        advanced_part=None if part is None else Decimal(part),
    )


@pytest.mark.parametrize(
    ("answer", "expected"),
    [(None, False), ("not_authorised", False), ("authorised", True)],
)
def test_advance_respects_the_required_authorisation(
    answer: str | None, expected: bool
) -> None:
    """The insurer pays unless the employer states the required authorisation."""
    code = "inail_advance"
    rules = _rules(advanced=True, requires_advance_authorisation=True)
    employer = (
        None
        if answer is None
        else EmployerProfile(Headcount(20), options={code: answer})
    )
    assert (
        employer_advances(rules, _terms(permanent=True, employer=employer), _ON)
        is expected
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
        ({"advanced_from": _INJURY}, True, True),
        ({"advanced_from": _INJURY + timedelta(days=1)}, True, False),
        ({"advanced_from": _INJURY - timedelta(days=1)}, True, True),
    ],
)
def test_the_contract_decides_the_advance(
    changes: dict[str, object], *, permanent: bool, advances: bool
) -> None:
    """A clause can advance it to the permanent workers alone."""
    terms = cast("InsuredTerms", SimpleNamespace(permanent=permanent))
    assert employer_advances(_rules(**changes), terms, _INJURY) is advances


def test_the_law_advances_nothing() -> None:
    """Without a clause INAIL pays the worker."""
    terms = cast("InsuredTerms", SimpleNamespace(permanent=True))
    assert employer_advances(None, terms, _INJURY) is False


def test_each_day_takes_the_share_that_holds_on_it() -> None:
    """AIOP-ARIS: the whole to the 90th day, 0.80 from the 91st: 10 + 8 + 8."""
    shares = {_ON + timedelta(days=n): Decimal(10) for n in (90, 91, 92)}
    rules = _clause("sanita-privata-aiop-aris")
    assert advanced_part(rules, _ON, shares) == Decimal("26.00")
    whole = {_ON + timedelta(days=n): Decimal(10) for n in (89, 90)}
    assert advanced_part(rules, _ON, whole) is None


def test_a_share_ends_with_the_treatment() -> None:
    """UNEBA: 80% of 10.01 on the 179th day after, 8.008; nothing on the 180th."""
    shares = {_ON + timedelta(days=n): Decimal("10.01") for n in (179, 180)}
    assert str(advanced_part(_clause("uneba-uneba"), _ON, shares)) == "8.01"


@pytest.mark.parametrize(
    ("permanent", "apprentice", "carenza"),
    [(True, False, 1), (False, True, 1), (False, False, None)],
    ids=["permanent", "apprentice", "fixed-term"],
)
def test_a_clause_can_leave_the_fixed_term_out(
    *, permanent: bool, apprentice: bool, carenza: int | None
) -> None:
    """Autoferrotranvieri: the law alone, no top-up."""
    clause = _clause("autoferrotranvieri-internavigatori")
    terms = _terms(permanent=permanent, apprentice=apprentice)
    rules = worker_rules(clause, terms, _ON)
    assert rules.carenza_rate == (None if carenza is None else Decimal(carenza))
    assert bool(rules.integration_bands) is (carenza is not None)


def test_a_clause_silent_on_the_fixed_term_reaches_it() -> None:
    """UNEBA art. 69 pays it like the others."""
    clause = _clause("uneba-uneba")
    assert worker_rules(clause, _terms(permanent=False), _ON) == clause


@pytest.mark.parametrize(
    "changes",
    [
        {"advanced": False},
        {"extra_months_withheld": True},
        {"advanced_shares": ({"day_from": 2, "share": "0.80"},)},
        {
            "advanced_shares": (
                {"day_from": 1, "share": "0.80"},
                {"day_from": 1, "share": "0.60"},
            )
        },
    ],
    ids=["no-advance", "withheld-later", "not-from-day-one", "twice"],
)
def test_a_share_needs_an_advance_from_the_first_day(
    changes: dict[str, object],
) -> None:
    """The model refuses the others."""
    message = (
        "Value error, injury advance shares need an advance with no part withheld "
        "later, from day 1 up; got ["
    )
    with pytest.raises(ValidationError, match=re.escape(message)):
        _clause("uneba-uneba", **changes)


@pytest.mark.parametrize("share", ["0", "1.01"])
def test_a_share_is_above_zero_and_at_most_one(share: str) -> None:
    """Nothing advanced is written with ``advanced``."""
    with pytest.raises(ValidationError):
        InjuryAdvanceShare(day_from=1, share=Decimal(share))


def test_a_first_day_needs_an_advance() -> None:
    """``advanced_from`` alone is refused."""
    with pytest.raises(ValidationError, match=r"error, advanced_from is the first day"):
        _rules(advanced=False, advanced_from=_INJURY)
