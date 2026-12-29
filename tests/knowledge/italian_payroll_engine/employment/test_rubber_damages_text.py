"""Signed base Art. 29 c. 2 (PDF p. 59): damage instalments.

"Le trattenute per risarcimento danni devono essere rateizzate in modo che la
retribuzione mensile non subisca riduzioni superiori al 10% del suo importo."
The caller supplies each documented loss. At level I the cap on the monthly
regular base is 10%; two losses must share it, rather than each take 10%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    DamageClaim,
    DamagedThing,
    NoPensionFund,
    Permanent,
    PersonalWithholding,
    PersonalWithholdingKind,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_two_damages_share_the_monthly_cap() -> None:
    """The oldest loss takes the cap; the newer one waits for the next run."""
    day = date(2026, 1, 1)
    losses = tuple(
        PersonalWithholding(
            key,
            PersonalWithholdingKind.EMPLOYER_ADVANCE,
            day,
            day,
            Decimal(300),
            damage=DamageClaim(DamagedThing.OTHER, gross_fault=False),
        )
        for key in ("a", "b")
    )
    result = regular_period(
        employment=Employment(
            ccnl_id="gomma-plastica-federazione-gomma-plastica",
            level_code="I",
            seniority=new_hire(2026),
            roles=frozenset(),
            tfr_fund=no_tfr_fund(2026),
            tfr_treasury_fund=False,
            contract_type=Permanent(),
            pension_fund=NoPensionFund(),
            personal_withholdings=losses,
        )
    )
    taken = {
        d.inputs["withholding_id"]: d.amount
        for d in result.decisions
        if "withholding_id" in d.inputs
    }
    assert taken == {"a": Decimal("161.47")}
