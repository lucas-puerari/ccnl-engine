"""Validation of the pension fund enrolment."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.inputs import Employment, Permanent
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment


def test_valid_enrolment() -> None:
    """A code, a rate in [0, 1] and the TFR choice are accepted."""
    enrolment = PensionFundEnrolment("ALIFOND", Decimal("0.01"), tfr_to_fund=False)
    assert enrolment.fund_code == "ALIFOND"
    employment = Employment(
        ccnl_id="x",
        level_code="1",
        pension_fund=enrolment,
        contract_type=Permanent(),
    )
    assert employment.pension_fund is enrolment


@pytest.mark.parametrize(
    ("code", "rate", "tfr", "message"),
    [
        (1, Decimal("0.01"), True, "fund_code must be a non-blank str"),
        ("ALIFOND", 0.01, True, "employee_rate must be a finite Decimal"),
        ("ALIFOND", Decimal("0.01"), "yes", "tfr_to_fund must be a bool"),
        ("", Decimal("0.01"), True, "must be a non-blank str"),
        ("ALIFOND", Decimal("-0.01"), True, ">= 0 and <= 1"),
        ("ALIFOND", Decimal("1.01"), True, ">= 0 and <= 1"),
        ("ALIFOND", Decimal("NaN"), True, ">= 0 and <= 1"),
        ("ALIFOND", Decimal(0), False, "confers the TFR alone"),
    ],
)
def test_invalid_enrolment(
    code: object, rate: object, tfr: object, message: str
) -> None:
    """A wrong type, an empty code, a rate outside [0, 1] or none at all."""
    with pytest.raises(InvalidInputError, match=message) as exc:
        PensionFundEnrolment(code, rate, tfr)  # type: ignore[arg-type]
    assert exc.value.feature == "pension_fund"


def test_employment_rejects_another_type() -> None:
    """Employment.pension_fund must be an enrolment or None."""
    with pytest.raises(InvalidInputError, match="pension_fund must be"):
        Employment(
            ccnl_id="x",
            level_code="1",
            pension_fund="ALIFOND",  # type: ignore[arg-type]
            contract_type=Permanent(),
        )


def test_conversion_date_needs_the_conversion() -> None:
    """A request date without the option states nothing to convert."""
    with pytest.raises(InvalidInputError, match="needs seniority_to_fund") as exc:
        PensionFundEnrolment(
            "PREVIAMBIENTE",
            Decimal("0.013"),
            tfr_to_fund=True,
            seniority_converted_on=date(2024, 3, 1),
        )
    assert exc.value.feature == "pension_fund"


@pytest.mark.parametrize("share", [Decimal(0), Decimal("1.01"), Decimal("-0.5")])
def test_tfr_share_is_a_positive_fraction(share: Decimal) -> None:
    """The share paid to the fund is in (0, 1]."""
    with pytest.raises(InvalidInputError, match="tfr_share") as exc:
        PensionFundEnrolment("FONTE", Decimal(0), tfr_to_fund=True, tfr_share=share)
    assert exc.value.feature == "pension_fund"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("paper_enrolment", "yes"),
        ("young_member", "yes"),
        ("seniority_converted_on", "2024-01-01"),
        ("enrolled_on", "2024-01-01"),
        ("conventional_base", Decimal(-1)),
        ("conventional_base", "100"),
        ("extra_deduction", Decimal(-1)),
    ],
)
def test_optional_fields_reject_invalid_values(field: str, value: object) -> None:
    """Optional facts retain their type and nonnegative amount constraints."""
    with pytest.raises(InvalidInputError) as exc:
        PensionFundEnrolment("FONTE", Decimal("0.01"), True, **{field: value})  # type: ignore[arg-type]
    assert exc.value.feature == "pension_fund"
    assert exc.value.field == f"PensionFundEnrolment.{field}"
