"""Legno arredamento: how much a fine and a damage take off the net pay.

CCNL of 2010: art. 79 (PDF p. 117) a fine "fino all'importo di tre quote orarie
della retribuzione base"; arts. 98 and 115 (pp. 128, 138) three hours too.  Art.
51 (p. 96): a damage is withheld "nella misura massima del 10% della normale
retribuzione di ogni periodo di paga", and the rest whole at the end.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PersonalWithholding,
    PersonalWithholdingKind,
)
from italian_payroll_engine.personal_withholding.damage.inputs import (
    DamageClaim,
    DamagedThing,
)
from tests.knowledge.italian_payroll_engine.legno_cases import month

pytestmark = pytest.mark.census("legno-arredamento-federlegno")
_HIRED, _DAY = date(2026, 1, 1), date(2026, 9, 1)


def test_a_fine_of_three_hours() -> None:
    """60.00 asked at AS1: 2,246.71 / 174 x 3 = 38.74."""
    result = month("AS1", (2026, 9), DisciplinaryFineEvent(_DAY, Decimal(60)))

    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("disciplinary")
    ] == [Decimal("38.74")]


@pytest.mark.parametrize(
    ("end", "taken"),
    [
        pytest.param(None, "225.70", id="employed"),
        pytest.param(date(2026, 9, 30), "300.00", id="leaving"),
    ],
)
def test_a_damage_by_instalments(end: date | None, taken: str) -> None:
    """300.00 of damage at AS1: 10% of 2,257.04 is 225.70 a month."""
    damage = PersonalWithholding(
        "damage",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        _DAY,
        _DAY,
        Decimal(300),
        None,
        damage=DamageClaim(DamagedThing.OTHER, gross_fault=True),
    )
    spell = {"employment_period": EmploymentPeriod(_HIRED, end)}

    result = month(
        "AS1", (2026, 9), employment={**spell, "personal_withholdings": (damage,)}
    )

    assert [d.amount for d in result.decisions if "withholding_id" in d.inputs] == [
        Decimal(taken)
    ]
