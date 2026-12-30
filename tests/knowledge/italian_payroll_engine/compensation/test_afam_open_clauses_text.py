"""AFAM signed tables D4 and D6 (2025 agreement p. 63, 2027 p. 31).

Art. 101(3) 2018 caps the teacher's fine at four hourly wages;
the 2026 first-band D2 salary is 30,280.92/12 = 2,523.41.
Art. 16 2005 p. 16 fixes notice at two, three, four months.
Art. 37 2005 p. 28 allows pay for authorized excess hours or rest instead.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
    gross_before_public_tfr,
)
from tests.knowledge.italian_payroll_engine.support import regular_period
from tests.knowledge.italian_payroll_engine.termination.builders import length

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("afam-aran")


def _run(
    *events: SicknessEpisode,
    level: str = "ASSISTENTE",
    years: int = 0,
    month: int = 3,
    elements: tuple[IndividualElement, ...] = (),
) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id="afam-aran",
        level_code=level,
        employment_period=EmploymentPeriod(date(2026 - years, 1, 1)),
        month=month,
        individual_elements=elements,
    )


@pytest.mark.parametrize(
    ("level", "years", "month", "code", "expected"),
    [
        ("RICERCATORE", 0, 3, "RPR_0", "147.72"),
        ("RICERCATORE", 15, 3, "RPR_15", "172.28"),
        ("RICERCATORE", 28, 3, "RPR_28", "213.69"),
        ("OPERATORE", 0, 3, "CIA", "115.90"),
        ("ASSISTENTE", 0, 3, "CIA", "126.98"),
        ("FUNZIONARIO", 0, 3, "CIA", "126.98"),
    ],
)
def test_2025_allowances_in_2026(
    level: str, years: int, month: int, code: str, expected: str
) -> None:
    """D4 and D6 2022-2024 pp. 63-64: values from 1 January 2025."""
    assert amounts(
        _run(level=level, years=years, month=month), f"allowance_{code}"
    ) == [Decimal(expected)]


def test_2027_allowances() -> None:
    """2025-2027 D4 and D6 p. 31: 156.32 and 123.40 per month."""

    def pay(level: str) -> PeriodResult:
        start = date(2027, 1, 1)
        worker = Employment(
            ccnl_id="afam-aran",
            level_code=level,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(start),
            seniority=SeniorityFact.since(start, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
        )
        return regular_period(year=2027, month=3, employment=worker)

    assert amounts(pay("RICERCATORE"), "allowance_RPR_0") == [Decimal("156.32")]
    assert amounts(pay("OPERATORE"), "allowance_CIA") == [Decimal("123.40")]


def test_medical_incapacity_uses_sickness_treatment() -> None:
    """Art. 170(11-12) pp. 199-200: one day is sickness.

    Monthly base 1,698.52 plus CIA 126.98: 1/30 of both is 60.85;
    only 1/30 of base, 56.62, is paid in the first ten days (art. 71).
    """
    result = _run(SicknessEpisode("medical", date(2026, 3, 10), date(2026, 3, 10)))
    assert [i.amount for i in result.pay_items if i.kind == "absence_deduction"] == [
        Decimal("60.85")
    ]
    assert [i.amount for i in result.pay_items if i.kind == "sickness_item"] == [
        Decimal("56.62")
    ]


def test_notice_middle_boundary() -> None:
    """Art. 16 p. 16: 60 months = two, 61-120 = three, 121 = four."""
    assert [
        length("afam-aran", "ASSISTENTE", months) for months in (60, 61, 120, 121)
    ] == [(2, 0), (3, 0), (3, 0), (4, 0)]


def test_authorized_overtime_or_rest_is_a_caller_fact() -> None:
    """Art. 37 p. 28: local rate EUR 20/hour, 3 hours pay 60, rest pays zero."""
    rest = _run()
    paid = _run(
        elements=(
            IndividualElement(
                "authorized_excess_hours", Decimal(60), extra_months=False
            ),
        )
    )
    assert gross_before_public_tfr(paid) - gross_before_public_tfr(rest) == Decimal(60)
    assert amounts(rest, "authorized_excess_hours") == []
