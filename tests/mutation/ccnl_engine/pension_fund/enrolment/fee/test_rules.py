"""The enrolment fee of a fund: the month it falls in and its two shares."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.pension_fund.enrolment.fee.rules import (
    EnrolmentFeeDue,
    enrolment_fee_due,
)
from ccnl_engine.pension_fund.inputs import PensionFundEnrolment

_FUNDS = load_ccnl("commercio-confcommercio").parameters.employer_funds
_FONTE = next(f for f in _FUNDS if f.code == "FONTE")
_HIRED = date(2026, 1, 1)
_FEE = EnrolmentFeeDue(employer=Decimal("11.88"), employee=Decimal("3.62"))


def _due(
    enrolled_on: date | None, competence: date, hired: date | None = _HIRED
) -> EnrolmentFeeDue:
    enrolment = PensionFundEnrolment(
        "FONTE", Decimal("0.0055"), tfr_to_fund=True, enrolled_on=enrolled_on
    )
    return enrolment_fee_due(_FONTE, enrolment, hired, competence)


@pytest.mark.parametrize(
    ("enrolled_on", "competence", "hired", "expected"),
    [
        (date(2026, 3, 31), date(2026, 3, 1), _HIRED, _FEE),
        (date(2026, 1, 1), date(2026, 1, 1), _HIRED, _FEE),
        (date(2026, 3, 31), date(2026, 3, 1), None, _FEE),
        (date(2026, 3, 31), date(2026, 4, 1), _HIRED, EnrolmentFeeDue()),
        (date(2026, 3, 31), date(2027, 3, 1), _HIRED, EnrolmentFeeDue()),
        (date(2025, 12, 31), date(2026, 1, 1), _HIRED, EnrolmentFeeDue()),
        (date(2025, 12, 31), date(2025, 12, 1), None, EnrolmentFeeDue()),
        (None, date(2026, 1, 31), _HIRED, EnrolmentFeeDue(unknown=True)),
        (None, date(2026, 2, 1), _HIRED, EnrolmentFeeDue()),
        (None, date(2027, 1, 1), _HIRED, EnrolmentFeeDue()),
        (None, date(2026, 1, 1), None, EnrolmentFeeDue()),
    ],
    ids=[
        "month-of-joining",
        "joined-at-hiring",
        "hiring-unknown",
        "month-after",
        "same-month-next-year",
        "joined-before-hiring",
        "before-the-fee-applied",
        "unknown-in-month-of-hiring",
        "unknown-later",
        "unknown-same-month-next-year",
        "unknown-without-hiring",
    ],
)
def test_the_fee_of_the_run(
    enrolled_on: date | None,
    competence: date,
    hired: date | None,
    expected: EnrolmentFeeDue,
) -> None:
    """The fee falls once, in the month of joining, not before the hiring."""
    assert _due(enrolled_on, competence, hired) == expected


def test_a_fund_without_a_fee_charges_none() -> None:
    """A fund whose bundle holds no fee asks for no day of joining."""
    fund = _FONTE.model_copy(update={"enrolment_fee": None})
    enrolment = PensionFundEnrolment("FONTE", Decimal("0.0055"), tfr_to_fund=True)
    assert enrolment_fee_due(fund, enrolment, _HIRED, _HIRED) == EnrolmentFeeDue()


def test_the_day_of_joining_must_be_a_date() -> None:
    """A string is refused."""
    with pytest.raises(InvalidInputError, match="enrolled_on"):
        PensionFundEnrolment(
            "FONTE",
            Decimal("0.0055"),
            tfr_to_fund=True,
            enrolled_on="2026-03-01",  # type: ignore[arg-type]
        )
