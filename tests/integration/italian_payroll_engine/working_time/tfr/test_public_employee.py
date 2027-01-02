"""A public employee under the TFS accrues no TFR, so no TFR notice is given.

DPCM 20 December 1999 art. 1 cc. 2 and 6: the TFR is of who opted out of the
trattamento di fine servizio, or was hired after 2000.  The dirigente of the
sanità, January 2026: the base of the TFS is 80% of 4,859.33 = 3,887.46, with
the night supplement or without: tabellare and advance 3,885.07, medical
specificity 728.15 and exclusivity 246.11 (INPDAP note 31 of 2008, p. 3).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PeriodResult
from italian_payroll_engine.events import NightShiftEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent, PublicEndOfService
from italian_payroll_engine.working_time.tfr.rules import SUPPLEMENT_TFR_NOT_READ
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

_NIGHT = NightShiftEvent(date(2026, 1, 12), Decimal("100.00"), regular=True)


def _january(regime: PublicEndOfService) -> PeriodResult:
    employment = Employment(
        ccnl_id="dirigenza-sanitaria-medico-veterinaria-aran",
        level_code="DIRIGENTE",
        seniority=new_hire(),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        public_end_of_service=regime,
    )
    return regular_period(
        employment=employment, current_year=employment_only(), events=(_NIGHT,)
    )


@pytest.mark.parametrize(
    ("regime", "notices"),
    [(PublicEndOfService.TFS, 0), (PublicEndOfService.TFR_EMPLOYER, 1)],
)
def test_the_notice_is_for_who_accrues_a_tfr(
    regime: PublicEndOfService, notices: int
) -> None:
    """The clause of this CCNL is not read: only the TFR has the notice."""
    codes = [i.code for i in _january(regime).issues]
    assert codes.count(SUPPLEMENT_TFR_NOT_READ) == notices


def test_the_base_of_the_tfs_leaves_the_premium_out() -> None:
    """3,887.46, as without the night."""
    result = _january(PublicEndOfService.TFS)
    components = {c.name: c for c in result.contribution_breakdown.components}
    assert components["tfs_employee"].base == Decimal("3887.46")
