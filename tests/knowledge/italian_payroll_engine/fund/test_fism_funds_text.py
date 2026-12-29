"""FISM: the health cover, Espero and the welfare.

- Art. 45 bis (CCNL of 28 May 2025, p. 35): 7.00 euro a month "a totale carico del
  datore di lavoro" from 1 September 2025; accord of 7 July 2026, p. 6: 84.50 a year,
  7.042 a month, from 30 June 2026.  Fixed terms "superiore a tre mesi"; out when
  "inferiore a tre mesi": exactly three are in, a declared reading.  With the 10% of
  solidarity: 7.70 and 7.74.
- Art. 54 (p. 39) and annex 5 (p. 79): 1% from each on the TFR base, 16.60 on
  1,659.55, and the whole TFR; half of it at least for who was insured before 29 April
  1993: 114.63 a month, 57.32 of it.
- Art. 45 (accord, pp. 4-5): 100 euro of welfare a year in 2026 and 2027 by 24
  December, in proportion to the hours, for who is in service from 1 September or
  hired by 31 December, and fixed terms of three months of the year; who leaves from
  September has it at the end.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import WelfareEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    FixedTerm,
    PensionFundEnrolment,
    Permanent,
)
from tests.knowledge.italian_payroll_engine.fism_cases import items, school

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("scuole-materne-fism")

_JANUARY = date(2026, 1, 1)


def _extended(first_end: date) -> FixedTerm:
    """Return a fixed term made longer after ``first_end``.

    Accord of 2026, art. 6 (p. 6): "inferiore a tre mesi, anche se seguita da
    proroga di qualsiasi durata, rimane escluso".

    Returns:
        The contract of the run.
    """
    return FixedTerm(renewals=0, first_term_ends_on=first_end)


@pytest.mark.parametrize(("month", "paid"), [(3, "7.00"), (6, "7.00"), (7, "7.04")])
def test_the_health_cover(month: int, paid: str) -> None:
    """Of the employer alone, and whole on half the hours."""
    result = school(month=month, hours=16)

    assert items(result, "asi_scuola")[0] == Decimal(paid)


@pytest.mark.parametrize(
    ("contract", "ended", "paid"),
    [
        (Permanent(), None, ["7.00", "0.70"]),
        (Apprentice(months_elapsed=0, track="livelli_4_8"), None, ["7.00", "0.70"]),
        (FixedTerm(renewals=0), date(2026, 3, 31), ["7.00", "0.70"]),
        (FixedTerm(renewals=0), date(2026, 3, 30), []),
        (_extended(date(2026, 2, 28)), date(2026, 6, 30), []),
        (_extended(date(2026, 2, 28)), None, []),
        (_extended(date(2026, 3, 31)), date(2026, 6, 30), ["7.00", "0.70"]),
    ],
    ids=[
        "permanent",
        "apprentice",
        "three-months",
        "a-day-less",
        "two-months-extended",
        "two-months-extended-without-end",
        "three-months-extended",
    ],
)
def test_who_has_the_health_cover(
    contract: Permanent | Apprentice | FixedTerm, ended: date | None, paid: list[str]
) -> None:
    """Hired on 1 January; the solidarity contribution goes with it."""
    result = school(hired=_JANUARY, ended=ended, contract_type=contract)

    assert items(result, "asi_scuola") == [Decimal(amount) for amount in paid]


@pytest.mark.parametrize(("share", "to_fund"), [("1", "1"), ("0.5", "0.5")])
def test_espero(share: str, to_fund: str) -> None:
    """1% from each, and the TFR whole or by half."""
    fund = PensionFundEnrolment(
        "ESPERO",
        Decimal("0.01"),
        tfr_to_fund=True,
        tfr_share=Decimal(share),
        enrolled_on=date(2025, 1, 1),
    )
    result = school(pension_fund=fund)
    decisions = {d.capability: d for d in result.decisions}
    inputs = decisions["pension_fund_contribution"].inputs

    assert (inputs["employer"], inputs["employee"]) == (
        Decimal("16.60"),
        Decimal("16.60"),
    )
    assert decisions["tfr"].amount == Decimal("114.63")
    assert decisions["tfr"].inputs["fund_share"] == Decimal(to_fund)


def test_espero_takes_no_less_than_one_percent() -> None:
    """A worker who offers half a point is refused."""
    fund = PensionFundEnrolment(
        "ESPERO", Decimal("0.005"), tfr_to_fund=True, enrolled_on=date(2025, 1, 1)
    )
    with pytest.raises(InvalidInputError, match=r"below the minimum 0\.01"):
        school(pension_fund=fund)


def _named(result: PeriodResult) -> list[str]:
    return [
        i.message.split(" of welfare")[0].rsplit("make ", 1)[-1]
        for i in result.issues
        if i.code == "welfare_credit_due"
    ]


@pytest.mark.parametrize(
    ("result", "named"),
    [
        (school(month=12), ["100.00 euro"]),
        (school(month=12, hours=16), ["50.00 euro"]),
        (school(month=11), []),
        (school(month=1), []),
        (school(month=9, ended=date(2026, 9, 30)), ["100.00 euro"]),
        (school(month=8, ended=date(2026, 8, 31)), []),
        (school(month=12, hired=date(2026, 12, 31)), ["100.00 euro"]),
        (school(WelfareEvent(date(2026, 12, 20), Decimal(100)), month=12), []),
    ],
    ids=[
        "december",
        "half-time",
        "november",
        "january",
        "leaves-in-september",
        "leaves-in-august",
        "hired-in-december",
        "given",
    ],
)
def test_the_welfare(result: PeriodResult, named: list[str]) -> None:
    """It is named to the employer and is no sum of the payslip."""
    assert _named(result) == named


@pytest.mark.parametrize(
    ("hired", "named"),
    [(date(2026, 10, 1), 1), (date(2026, 10, 2), 0)],
    ids=["three-months", "a-day-less"],
)
def test_the_welfare_of_a_fixed_term(hired: date, named: int) -> None:
    """Three months of the year at 31 December."""
    contract = FixedTerm(renewals=0, term_ends_on=date(2027, 6, 30))
    result = school(month=12, hired=hired, contract_type=contract)

    assert len(_named(result)) == named
