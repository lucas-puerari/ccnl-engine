"""The all-inclusive hourly pay of the Turismo extra and surroga workers.

Art. 155(3) of the 2010 text: the hourly pay "è comprensivo degli effetti
derivanti da tutti gli istituti economici diretti ed indiretti [...] ivi
compresi i ratei di tredicesima e quattordicesima mensilità, nonché di
trattamento di fine rapporto". Level 5 in May 2026: 5 hours x 14.85 =
74.25, with no TFR (74.25 / 13.5 = 5.50 before), no extra-month ratei and
no leave; the same worker without the role accrues all three.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import ContributableHours, FixedTerm, NoPensionFund
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.legal_scenario

_SLUG = "turismo-federalberghi"
_EXTRA = frozenset({"extra"})


def _worker(roles: frozenset[str]) -> Employment:
    return Employment(
        ccnl_id=_SLUG,
        level_code="5",
        contract_type=FixedTerm(),
        seniority=new_hire(2026),
        pension_fund=NoPensionFund(),
        roles=roles,
    )


def _tfr(roles: frozenset[str]) -> tuple[Decimal, int, int]:
    result = regular_period(
        employment=_worker(roles),
        year=2026,
        month=5,
        ordinary_hours_worked=ContributableHours(Decimal(5)),
    )
    tfr = sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account is AccountKind.TFR_ACCRUAL
        ),
        Decimal(0),
    )
    return tfr, len(result.extra_months), len(result.leave_balances)


def test_the_extra_accrues_no_tfr_no_ratei_and_no_leave() -> None:
    """74.25 of all-inclusive pay accrues nothing; without the role it does."""
    assert _tfr(_EXTRA) == (Decimal("0.00"), 0, 0)
    tfr, ratei, _ = _tfr(frozenset())
    assert tfr > 0
    assert ratei == 2
