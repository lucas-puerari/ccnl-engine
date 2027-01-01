"""The instalments of the damages of a month, their end and their notices."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.inputs import (
    DamageClaim,
    DamagedThing,
    PersonalWithholding,
    PersonalWithholdingKind,
)
from italian_payroll_engine.personal_withholding.damage.services import (
    _measured,
    post_with_damages,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
_ADVANCE = PersonalWithholdingKind.EMPLOYER_ADVANCE
_OTHER = DamageClaim(DamagedThing.OTHER, gross_fault=False)


def _one(
    key: str,
    cost: int,
    *,
    day: int = 1,
    starts: date | None = None,
    installment: Decimal | None = None,
    claim: DamageClaim | None = _OTHER,
) -> PersonalWithholding:
    told = date(2026, 6, day)
    return PersonalWithholding(
        key, _ADVANCE, told, starts or told, Decimal(cost), installment, damage=claim
    )


def test_measured_damage_takes_the_clause_charge_in_full_at_the_end() -> None:
    """Three quarters of a 2,000 EUR loss, all from the last pay."""
    rules = load_ccnl("logistica-trasporto-confetra").work_rules
    assert rules is not None
    assert rules.damage_charge is not None

    measured, _ = _measured(rules.damage_charge, _one("a", 2000))

    assert measured is not None
    assert measured.total_due == Decimal(2000) * Decimal("0.75")
    assert measured.whole_at_end is True


def test_a_ccnl_without_work_rules_refuses_them_too() -> None:
    """No rules, no measure."""
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(personal_withholdings=(_one("a", 2000),)),
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(work_rules=None),
                tctx=SimpleNamespace(competence=date(2026, 6, 1)),
            ),
        ),
    )
    with pytest.raises(MissingRuleError):
        post_with_damages(ctx, ())


def test_the_facts_are_of_an_advance() -> None:
    """A garnishment has none, and the instalment is optional with them alone."""
    day = date(2026, 6, 1)
    with pytest.raises(InvalidInputError, match="only to an employer_advance"):
        PersonalWithholding(
            "a",
            PersonalWithholdingKind.ORDINARY,
            day,
            day,
            Decimal(900),
            damage=_OTHER,
        )
    with pytest.raises(InvalidInputError, match=r"PersonalWithholding\.installment"):
        _one("a", 900, claim=None)
    with pytest.raises(InvalidInputError, match=r"PersonalWithholding\.damage"):
        _one("a", 900, claim="van")  # type: ignore[arg-type]
