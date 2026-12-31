"""Commercio Confcommercio, overtime and supplements in the 2026 text.

- art. 152 (PDF p. 180): overtime at 15% from the 41st to the 48th weekly
  hour, 20% beyond, 30% on holidays and Sundays, 50% at night;
- art. 97 (PDF p. 97): part-time supplementary hours at 35%;
- art. 154 (PDF p. 181): ordinary night work from 22 to 6 at 15%;
- art. 155 and the following (PDF pp. 182-185): work on a holiday paid as
  holiday overtime, 30% with the hours paid apart; on the weekly rest day
  the 30% alone.

The 35% of art. 96 (PDF p. 97) and the 15% of art. 154 (PDF p. 182) are on
"la quota oraria della retribuzione di fatto di cui all'art. 212", which holds
a superminimo; the 15% of art. 152 is on the normale retribuzione.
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
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.working_time.overtime.hourly.rules import (
    HOURLY_RATE_DERIVED,
)

_WORK = load_ccnl("commercio-confcommercio").work_rules
_SUPPLEMENTS = None if _WORK is None else _WORK.time_supplements
_DAY = date(2026, 6, 1)


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("code", "rate", "threshold"),
    [
        ("OT_DIURNO", "0.15", None),
        ("OT_DIURNO_EXTRA", "0.20", 48),
        ("OT_FESTIVO", "0.30", None),
        ("OT_NOTTURNO", "0.50", None),
        ("OT_SUPPLEMENTARE_PT", "0.35", None),
    ],
)
def test_the_overtime_of_arts_97_and_152(
    code: str, rate: str, threshold: int | None
) -> None:
    """Each overtime band, its rate and its weekly threshold."""
    assert _SUPPLEMENTS is not None
    band = next(b for b in _SUPPLEMENTS.overtime_bands if b.code == code)

    assert band.rate.value_at(_DAY) == Decimal(rate)
    assert band.hour_threshold_per_week == threshold


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("code", "rate", "apart"),
    [
        ("TDS_NOTTURNO", "0.15", False),
        ("TDS_FESTIVO", "0.30", True),
        ("TDS_RIPOSO", "0.30", False),
    ],
)
def test_the_supplements_of_arts_154_and_155(
    code: str, rate: str, *, apart: bool
) -> None:
    """Ordinary night work, holiday work and work on the rest day."""
    assert _SUPPLEMENTS is not None
    band = next(b for b in _SUPPLEMENTS.supplement_bands if b.code == code)

    assert band.rate.value_at(_DAY) == Decimal(rate)
    assert band.hours_paid_apart is apart


def _paid(event: WorkEvent, *, part_time: bool = False) -> Decimal:
    """Return the pay of ``event`` for a level 4 with a superminimo of 200.

    Returns:
        The amount of the only line of the run beside the monthly pay.
    """
    hired = date(2025, 1, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                contract_type=Permanent(),
                weekly_hours=WeeklyHours(Decimal(20 if part_time else 40)),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                individual_elements=(
                    IndividualElement(
                        "superminimo",
                        Decimal(200),
                        absorbable=True,
                        as_of=date(2026, 1, 1),
                    ),
                ),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(event,)),
        )
    )
    (amount,) = (
        d.amount
        for d in result.decisions
        if d.reason_code in {HOURLY_RATE_DERIVED, "ccnl_supplement_applied"}
    )
    assert amount is not None
    return amount


@pytest.mark.census("commercio-confcommercio")
def test_the_night_premium_holds_the_superminimo() -> None:
    """Art. 154, on the retribuzione di fatto: 8 x 15% x 1981.68 / 168."""
    night = NightShiftEvent(date(2026, 3, 10), hours=Decimal(8))

    assert _paid(night) == Decimal("14.15")


@pytest.mark.census("commercio-confcommercio")
def test_the_supplementary_premium_holds_the_superminimo() -> None:
    """Art. 96, on the retribuzione di fatto: 2 x 1.35 x 1981.68 / 168."""
    extra = OvertimeEvent(
        date(2026, 3, 10), Decimal(2), kind=OvertimeKind.SUPPLEMENTARY
    )

    assert _paid(extra, part_time=True) == Decimal("31.85")
