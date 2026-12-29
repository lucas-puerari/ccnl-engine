"""Allowances the CCNL leaves out of the TFR base.

Art. 2120 c. 2 c.c.: the TFR counts every sum paid "salvo diversa
previsione dei contratti collettivi".  The CCNL of the dirigenza medica e
veterinaria leaves the indennità di specificità medico-veterinaria
(728.15) out of it: the TFR base of the dirigente is the minimum with the
advance of 2025-2027, 3846.60 + 38.47 = 3885.07, and so is the end-of-service
base of a public employee.

January 2026, hired that month, gross 3885.07 + 728.15 = 4613.22:

- TFR at the employer: TFR base 3885.07;
- TFS (INADEL, the CPS): base 80% of 3885.07 = 3108.06, worker 2.50% =
  77.7015 -> 77.70, administration 3.60% = 111.89016 -> 111.89.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import NoPensionFund, Permanent, PublicEndOfService
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.legal_scenario


def _january(regime: PublicEndOfService) -> PeriodResult:
    employment = Employment(
        ccnl_id="dirigenza-sanitaria-medico-veterinaria-aran",
        level_code="DIRIGENTE",
        seniority=new_hire(),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        public_end_of_service=regime,
    )
    return regular_period(employment=employment, current_year=employment_only())


def test_tfr_base_leaves_the_specificita_out() -> None:
    """3885.07 of a gross of 4859.33 (specificità 728.15, esclusività 246.11)."""
    result = _january(PublicEndOfService.TFR_EMPLOYER)
    assert result.period_gross == Decimal("4859.33")
    (tfr,) = [d for d in result.decisions if d.capability == "tfr"]
    assert tfr.inputs["base"] == Decimal("3885.07")


def test_end_of_service_base_leaves_it_out_too() -> None:
    """INADEL on 80% of 3885.07: 77.70 and 111.89."""
    result = _january(PublicEndOfService.TFS)
    components = {c.name: c for c in result.contribution_breakdown.components}
    assert components["tfs_employee"].base == Decimal("3108.06")
    assert components["tfs_employee"].amount == Decimal("77.70")
    assert components["tfs_employer"].amount == Decimal("111.89")
