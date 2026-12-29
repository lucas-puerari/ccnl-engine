"""Chimica art. 18 (CCNL 2018, PDF p. 73): the damages by instalments.

"Le trattenute per risarcimento danni devono essere rateizzate in modo che la
retribuzione mensile non subisca riduzioni superiori al 10% del suo importo."
D1, 2,420.26 in September 2026: 242.02 at most.  The caller states the
instalment, and the run does not check the limit.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import PersonalWithholding, PersonalWithholdingKind
from tests.knowledge.italian_payroll_engine.chimica_cases import month

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")


def test_a_damage_is_withheld_from_the_net() -> None:
    """242.02 of 600 in the month, with gross and contributions as before."""
    damage = PersonalWithholding(
        "damage",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 9, 1),
        date(2026, 9, 1),
        Decimal(600),
        Decimal("242.02"),
        whole_at_end=True,
    )
    plain = month(9)
    result = month(9, employment={"personal_withholdings": (damage,)})

    assert result.period_gross == plain.period_gross
    assert plain.period_net - result.period_net == Decimal("242.02")
