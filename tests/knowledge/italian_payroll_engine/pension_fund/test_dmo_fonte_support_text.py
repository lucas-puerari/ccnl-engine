"""DMO arts. 70 and 95: Fon.Te. and the support contract.

Testo Unico of 29 September 2025.  Art. 95: 1.55% of the employer on the pay of the
TFR.  Art. 70 (PDF p. 28), the contratto di sostegno all'occupazione: 1.05% for the
contract and the first 24 months after it becomes permanent.  Level IV with two
scatti, 1,823.00: 28.26 and 19.14.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import FixedTerm, PensionFundEnrolment
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)


@pytest.mark.census("dmo-federdistribuzione")
@pytest.mark.parametrize(("support", "employer"), [(False, "28.26"), (True, "19.14")])
def test_the_employer_rate_of_a_support_contract(
    employer: str, *, support: bool
) -> None:
    """1.55%, or 1.05% on a contract stated as one of support."""
    result = commercio_run(
        ccnl_id="dmo-federdistribuzione",
        level_code="IV",
        contract_type=FixedTerm(),
        pension_fund=PensionFundEnrolment(
            fund_code="FONTE",
            employee_rate=Decimal("0.0055"),
            tfr_to_fund=True,
            enrolled_on=date(2025, 1, 1),
            support_contract=support,
        ),
    )

    assert amounts(result, "pension_fund_employer") == [Decimal(employer)]
