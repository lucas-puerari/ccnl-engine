"""Both fund shares must exist before either can be withheld from pay."""

from decimal import Decimal

import pytest

from italian_payroll_engine.fund.solidarity.models import SolidarityFund
from italian_payroll_engine.fund.solidarity.services import owed_rates
from italian_payroll_engine.inputs import Permanent, WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)


@pytest.mark.parametrize(
    ("employee_rate", "employer_rate"),
    [
        (None, Decimal("0.003")),
        (Decimal("0.0015"), None),
    ],
)
def test_no_fund_contribution_when_one_share_is_missing(
    employee_rate: Decimal | None, employer_rate: Decimal | None
) -> None:
    """On EUR 2,000, the stated rates would be EUR 3 and EUR 6.

    Neither amount is owed when the other share is unspecified.
    """
    complete = SolidarityFund(
        code="complete",
        provenance=RuleProvenance(status=ProvenanceStatus.ASSUMED),
        employee_rate=Decimal("0.0015"),
        employer_rate=Decimal("0.003"),
    )
    # Model validation rejects partial rates; exercise the service's defensive
    # guard with a partially populated model received from an external source.
    fund = complete.model_copy(
        update={"employee_rate": employee_rate, "employer_rate": employer_rate}
    )
    assert owed_rates(fund, Permanent(), WorkerCategory.OPERAIO) is None
