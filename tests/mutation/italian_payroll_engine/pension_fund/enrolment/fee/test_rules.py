"""The enrolment fee of a fund: the month it falls in and its two shares."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.fund.models import EnrolmentFeeTiming
from italian_payroll_engine.pension_fund.enrolment.fee.rules import (
    EnrolmentFeeDue,
    enrolment_fee_due,
)
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment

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
    return enrolment_fee_due(_FONTE, enrolment, hired, competence, 0)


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


@pytest.mark.parametrize(
    "agreement",
    ["afam-aran", "istruzione-ricerca-aran", "dirigenza-istruzione-ricerca-aran"],
)
def test_espero_paper_enrolment(agreement: str) -> None:
    """Paper enrolment costs the worker EUR 2.58 once; online costs nothing."""
    fund = next(
        f for f in load_ccnl(agreement).parameters.employer_funds if f.code == "ESPERO"
    )
    joined = PensionFundEnrolment(
        "ESPERO", Decimal("0.01"), tfr_to_fund=True, enrolled_on=date(2026, 12, 17)
    )
    december = date(2026, 12, 1)
    paper = replace(joined, paper_enrolment=True)
    assert enrolment_fee_due(fund, paper, _HIRED, december, 0) == EnrolmentFeeDue(
        employee=Decimal("2.58")
    )
    assert enrolment_fee_due(fund, joined, _HIRED, december, 0) == EnrolmentFeeDue()
    assert (
        enrolment_fee_due(fund, paper, _HIRED, date(2027, 1, 1), 0) == EnrolmentFeeDue()
    )
    earlier = replace(paper, enrolled_on=date(2026, 12, 16))
    assert enrolment_fee_due(fund, earlier, _HIRED, december, 0) == EnrolmentFeeDue()


def _timed(
    timing: EnrolmentFeeTiming,
    enrolled_on: date | None,
    competence: date,
    hired: date | None,
) -> EnrolmentFeeDue:
    assert _FONTE.enrolment_fee is not None
    fee = _FONTE.enrolment_fee.model_copy(update={"timing": timing})
    fund = _FONTE.model_copy(update={"enrolment_fee": fee})
    enrolment = PensionFundEnrolment(
        "FONTE", Decimal("0.0055"), tfr_to_fund=True, enrolled_on=enrolled_on
    )
    return enrolment_fee_due(fund, enrolment, hired, competence, 0)


def _charged(
    timing: EnrolmentFeeTiming, enrolled_on: date, hired: date | None
) -> list[tuple[int, int]]:
    months = [(y, m) for y in (2026, 2027) for m in range(1, 13)]
    return [
        (y, m)
        for y, m in months
        if _timed(timing, enrolled_on, date(y, m, 1), hired) == _FEE
    ]


@pytest.mark.parametrize("hired", [_HIRED, date(2026, 11, 2), None])
@pytest.mark.parametrize(
    ("joined", "charged"),
    [(date(2026, 11, 30), (2026, 12)), (date(2026, 12, 1), (2027, 1))],
)
def test_the_month_after_the_joining(
    joined: date, charged: tuple[int, int], hired: date | None
) -> None:
    """The next month, across the year, whatever the hiring."""
    assert _charged(EnrolmentFeeTiming.NEXT_MONTH, joined, hired) == [charged]


@pytest.mark.parametrize(
    ("joined", "charged"),
    [
        ((2026, 2), (2026, 4)),
        ((2026, 3), (2026, 7)),
        ((2026, 4), (2026, 7)),
        ((2026, 5), (2026, 7)),
        ((2026, 6), (2026, 10)),
        ((2026, 7), (2026, 10)),
        ((2026, 8), (2026, 10)),
        ((2026, 9), (2027, 1)),
        ((2026, 10), (2027, 1)),
        ((2026, 11), (2027, 1)),
        ((2026, 12), (2027, 4)),
        ((2027, 1), (2027, 4)),
    ],
)
def test_the_quarterly_window(
    joined: tuple[int, int], charged: tuple[int, int]
) -> None:
    """The table of the Cometa vademecum, p. 12, for a worker in service."""
    window = EnrolmentFeeTiming.QUARTERLY_WINDOW
    assert _charged(window, date(*joined, 28), _HIRED) == [charged]
    assert _charged(window, date(*joined, 1), None) == [charged]


def test_the_window_of_a_new_hire_is_the_next_month() -> None:
    """Joined in the month of the hiring: the month after."""
    window = EnrolmentFeeTiming.QUARTERLY_WINDOW
    assert _charged(window, date(2026, 3, 31), date(2026, 3, 2)) == [(2026, 4)]
    assert _charged(window, date(2027, 3, 31), date(2026, 3, 2)) == [(2027, 7)]


@pytest.mark.parametrize(
    ("timing", "joined", "charged"),
    [
        (EnrolmentFeeTiming.NEXT_MONTH, date(2025, 12, 10), (2026, 1)),
        (EnrolmentFeeTiming.QUARTERLY_WINDOW, date(2025, 10, 10), (2026, 1)),
        (EnrolmentFeeTiming.QUARTERLY_WINDOW, date(2025, 12, 10), (2026, 4)),
    ],
)
def test_joined_before_the_amounts_on_file(
    timing: EnrolmentFeeTiming, joined: date, charged: tuple[int, int]
) -> None:
    """The amounts are those of the run, on file from 2026, not of the joining."""
    assert _charged(timing, joined, date(2024, 5, 2)) == [charged]


@pytest.mark.parametrize("timing", list(EnrolmentFeeTiming))
def test_the_unknown_day_blocks_the_run_that_would_carry_the_fee(
    timing: EnrolmentFeeTiming,
) -> None:
    """The hiring month, or the next one for the funds that charge it there."""
    expected = 1 if timing is EnrolmentFeeTiming.JOINING_MONTH else 2
    unknown = [
        m
        for m in range(1, 13)
        if _timed(timing, None, date(2026, m, 1), _HIRED).unknown
    ]
    assert unknown == [expected]


@pytest.mark.parametrize(
    ("rate", "contributors_only", "expected"),
    [
        ("0", True, EnrolmentFeeDue()),
        ("0", False, _FEE),
        ("0.0055", True, _FEE),
    ],
    ids=["tfr-alone", "tfr-alone-of-a-fund-that-charges-all", "contributor"],
)
def test_a_fee_of_the_contributors_alone(
    rate: str, contributors_only: bool, expected: EnrolmentFeeDue
) -> None:
    """Arco: the worker who confers the TFR alone owes none, known or not."""
    assert _FONTE.enrolment_fee is not None
    fee = _FONTE.enrolment_fee.model_copy(
        update={"contributors_only": contributors_only}
    )
    fund = _FONTE.model_copy(update={"enrolment_fee": fee})
    enrolment = PensionFundEnrolment(
        "FONTE", Decimal(rate), tfr_to_fund=True, enrolled_on=_HIRED
    )
    unknown = replace(enrolment, enrolled_on=None)
    asked = expected == _FEE
    assert enrolment_fee_due(fund, enrolment, _HIRED, _HIRED, 0) == expected
    assert enrolment_fee_due(fund, unknown, _HIRED, _HIRED, 0).unknown is asked


def test_a_fund_without_a_fee_charges_none() -> None:
    """A fund whose bundle holds no fee asks for no day of joining."""
    fund = _FONTE.model_copy(update={"enrolment_fee": None})
    enrolment = PensionFundEnrolment("FONTE", Decimal("0.0055"), tfr_to_fund=True)
    assert enrolment_fee_due(fund, enrolment, _HIRED, _HIRED, 0) == EnrolmentFeeDue()


def test_the_day_of_joining_must_be_a_date() -> None:
    """A string is refused."""
    with pytest.raises(InvalidInputError, match="enrolled_on"):
        PensionFundEnrolment(
            "FONTE",
            Decimal("0.0055"),
            tfr_to_fund=True,
            enrolled_on="2026-03-01",  # type: ignore[arg-type]
        )
