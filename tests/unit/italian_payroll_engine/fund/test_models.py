"""The contractual fund contribution of a CCNL rejects negative amounts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.fund.models import (
    ContractualFundContribution,
    EmployerFund,
    FundContributionBase,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)


def _series(value: str) -> TimeSeries:
    return TimeSeries(
        periods=(
            ValidityPeriod(
                gap_kind=SalaryGapKind.NOT_APPLICABLE,
                valid_from=date(2020, 1, 1),
                valid_until=date(2021, 1, 1),
            ),
            ValidityPeriod(
                value=Decimal(value), valid_from=date(2021, 1, 1), valid_until=None
            ),
        )
    )


def _contribution(value: str) -> ContractualFundContribution:
    return ContractualFundContribution(
        code="FONDAPI",
        description="Fondapi",
        monthly_by_level={"5": _series(value)},
        provenance=RuleProvenance(status=ProvenanceStatus.ASSUMED),
    )


def test_amount_and_gap_accepted() -> None:
    """A gap period and a non-negative amount are valid."""
    assert _contribution("6.80").monthly_by_level["5"].value_at(
        date(2026, 1, 1)
    ) == Decimal("6.80")


def test_negative_amount_rejected() -> None:
    """A negative monthly amount is a data-entry error."""
    with pytest.raises(ValidationError, match=r"monthly_by_level\[5\] must be >= 0"):
        _contribution("-1")


def test_fund_rate_series_names_and_values() -> None:
    """Each series is returned under its stable field name, including absent ones."""
    rate = _series("0.01")
    minimum = _series("0.02")
    young = _series("0.03")
    support = _series("0.04")
    erc = _series("0.05")
    monthly = _series("6")
    fund = EmployerFund(
        code="FUND",
        description="Fund",
        rate=rate,
        employee_min_rate=minimum,
        young_member_rate=young,
        support_contract_rate=support,
        erc_holder_rate=erc,
        enrolled_monthly=monthly,
    )

    assert fund.rate_series() == (
        ("rate", rate),
        ("employee_min_rate", minimum),
        ("young_member_rate", young),
        ("pre_1996_rate", None),
        ("support_contract_rate", support),
        ("erc_holder_rate", erc),
        ("enrolled_monthly", monthly),
    )


@pytest.mark.parametrize(
    ("base", "universal"),
    [
        (FundContributionBase.TFR_BASE, None),
        (FundContributionBase.CONTRACTUAL_MINIMUM, "0.01"),
    ],
    ids=["other-base", "universal-rate"],
)
def test_a_part_of_the_minimum_is_left_out_of_a_voluntary_minimum_alone(
    base: FundContributionBase, universal: str | None
) -> None:
    """Neither another base nor a rate owed for every worker can leave it out."""
    fields = {
        "code": "FUND",
        "description": "Fund",
        "rate": _series("0.01"),
        "contribution_base": base,
        "universal_rate": None if universal is None else _series(universal),
    }
    assert EmployerFund.model_validate(fields).minimum_leaves_out == {}
    with pytest.raises(ValidationError) as raised:
        EmployerFund.model_validate(
            fields | {"minimum_leaves_out": {"A": _series("5")}}
        )

    assert raised.value.errors()[0]["msg"] == (
        "Value error, fund FUND: minimum_leaves_out is for a voluntary minimum"
    )
