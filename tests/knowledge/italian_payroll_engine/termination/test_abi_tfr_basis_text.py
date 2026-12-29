"""Signed coordinated CCNL, art. 90, PDF pp. 219-220, CNEL 221747.

The 2023 temporary limited base ends on 30 June 2023. In March 2026
art. 90 includes the monthly stipendio for both professional areas and
quadri, and the continuous earnings of quadri.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("bancari-abi")


def _tfr(level: str, *elements: IndividualElement) -> Decimal:
    employment = Employment(
        ccnl_id="bancari-abi",
        level_code=level,
        contract_type=Permanent(),
        roles=frozenset(),
        seniority=SeniorityFact.since(
            date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        individual_elements=elements,
        tfr_treasury_fund=False,
    )
    result = regular_period(employment=employment, month=3)
    return sum(
        (
            entry.amount
            for entry in result.ledger_entries
            if entry.account is AccountKind.TFR_ACCRUAL
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("level", "stipendio", "expected"),
    [("3A1", "2742.34", "189.43"), ("QD3", "4396.88", "303.70")],
)
def test_the_ordinary_2026_tfr_base_is_the_full_monthly_stipendio(
    level: str, stipendio: str, expected: str
) -> None:
    """Art. 90 and annex 2 p. 296: stipendio/13.5 minus stipendio*0.005.

    At 3A1: 2742.34 / 13.5 - 13.7117 = 189.43; at QD3:
    4396.88 / 13.5 - 21.9844 = 303.70. No 2023 limited base remains.
    """
    assert stipendio in {"2742.34", "4396.88"}
    assert _tfr(level) == Decimal(expected)


@pytest.mark.parametrize("level", ["3A1", "QD3"])
def test_continuous_pay_enters_the_tfr(level: str) -> None:
    """Art. 90(2-3): stated 135 continuous pay adds about 9.33 TFR.

    135 / 13.5 - 135*0.005 = 9.325, rounded only at the end.
    """
    regular = _tfr(level)
    continuous = IndividualElement("continuous_allowance", Decimal(135))
    assert _tfr(level, continuous) - regular in {Decimal("9.32"), Decimal("9.33")}


@pytest.mark.parametrize("level", ["3A1", "QD3"])
def test_an_element_excluded_from_tfr_still_increases_the_ivs_deduction(
    level: str,
) -> None:
    """Art. 90 p. 219 excludes the element from the quota, not the IVS base.

    L. 297/1982 art. 3 c. 16 subtracts the employer's 0.50% IVS
    contribution on EUR 60, or EUR 0.30, even when the element is outside
    art. 90's annual remuneration. This is not a EUR 0.30 TFR quota bug.
    """
    regular = _tfr(level)
    excluded = IndividualElement("one_off_personal", Decimal(60), tfr_relevant=False)
    assert _tfr(level, excluded) == regular - Decimal("0.30")
