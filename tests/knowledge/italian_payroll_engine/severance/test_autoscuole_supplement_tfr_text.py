"""Autoscuole UNASCA: overtime and premiums in the TFR base.

Art. 33 c. 8 (p. 35) of the CCNL of 28 February 2023 closes the list of the
yearly pay ("tassativamente") with "qualsiasi importo erogato in maniera fissa
e continuativa".  Art. 16 c. 1 (p. 18) calls overtime "saltuario o
eccezionale": out.  Art. 15 (p. 17) puts night work in the normal hours: in
when it is regular.

Level 4, September 2026: 1,509.81 a month, 1,509.81 / 170 = 8.881235 an hour.

- Night, 20%: 8 hours are 8.881235 x 8 x 0.20 = 14.21; five nights 71.05.
- Saturday, 40%: 5 hours are 8.881235 x 5 x 1.40 = 62.17; two days 124.34.
- TFR of the month: 1,509.81 / 13.5 = 111.84.  With the nights: 1,580.86 /
  13.5 = 117.10, 5.26 more.  The overtime would add 9.21: 1,634.15 / 13.5 =
  121.05.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.events import NightShiftEvent, OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census("autoscuole-unasca")

_HIRED = date(2025, 1, 1)
_UNSTATED = "supplement_regularity_unstated"


def _nights(*, regular: bool | None) -> tuple[NightShiftEvent, ...]:
    return tuple(
        NightShiftEvent(date(2026, 9, day), hours=Decimal(8), regular=regular)
        for day in (7, 8, 9, 10, 11)
    )


def _run(*events: NightShiftEvent | OvertimeEvent) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 9),
            payment_date=date(2026, 9, 30),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=events),
        )
    )


def _base_and_quota(result: PeriodResult) -> tuple[object, object]:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return decision.inputs["base"], decision.inputs["quota"]


def _paid(result: PeriodResult) -> Decimal:
    return result.period_gross - Decimal("1509.81")


def _codes(result: PeriodResult) -> list[str]:
    return [i.code for i in result.issues if i.code.startswith("supplement_")]


@pytest.mark.parametrize(
    ("regular", "base", "quota"),
    [
        pytest.param(True, "1580.86", "117.10", id="permanent-nights"),
        pytest.param(False, "1509.81", "111.84", id="occasional-nights"),
    ],
)
def test_the_regular_nights_are_in_the_tfr(
    regular: bool, base: str, quota: str
) -> None:
    """71.05 of premium: 5.26 of TFR when the nights are regular."""
    result = _run(*_nights(regular=regular))

    assert _paid(result) == Decimal("71.05")
    assert _base_and_quota(result) == (Decimal(base), Decimal(quota))
    assert not _codes(result)


def test_unstated_nights_stay_out_with_one_notice() -> None:
    """The run asks whether the nights are regular and does not block."""
    result = _run(*_nights(regular=None))

    assert _base_and_quota(result) == (Decimal("1509.81"), Decimal("111.84"))
    (issue,) = (i for i in result.issues if i.code == _UNSTATED)
    assert not issue.blocks
    assert "71.05" in issue.message


def test_the_overtime_stays_out_even_when_regular() -> None:
    """124.34 paid, no TFR on it; in the base it would add 9.21."""
    result = _run(
        *(
            OvertimeEvent(
                date(2026, 9, day),
                Decimal(5),
                kind=OvertimeKind.SATURDAY,
                non_occasional=True,
            )
            for day in (5, 12)
        )
    )
    paid = _paid(result)

    assert paid == Decimal("124.34")
    assert _base_and_quota(result) == (Decimal("1509.81"), Decimal("111.84"))
    assert not _codes(result)
    other = (Decimal("1509.81") + paid) / Decimal("13.5")
    assert round(other, 2) - Decimal("111.84") == Decimal("9.21")
