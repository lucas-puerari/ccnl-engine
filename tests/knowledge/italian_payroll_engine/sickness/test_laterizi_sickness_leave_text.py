"""Laterizi: ferie (arts. 81, 88) and sickness (arts. 77, 93), CCNL 2020.

Art. 81, operai: "quattro settimane di ferie", 20 days.  Art. 88,
impiegati: 4 weeks "da 1 a 10 anni compiuti", "4 settimane più 1 giorno"
beyond 10 and "5 settimane" beyond 16: 20, 21 and 25 days.

Arts. 77 and 93: "per 6 mesi di calendario: 100%", "per ulteriori 6 mesi
di calendario: 50%", the absences summed "nell'arco temporale degli ultimi
30 mesi"; the operai on the net pay, the impiegati on the gross.  Months
of 30 days: days 1-180 in full, 181-360 at half, the job kept to day 420
(art. 33 as renewed in 2022: 14 months within 30).  The earlier sickness
ends ten days before the new one, so the treatment does not restart.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("laterizi-industria-f021")

_RULES = load_ccnl("laterizi-industria-f021").work_rules
_NEW = SicknessEpisode("new", date(2026, 3, 2), date(2026, 3, 11))
_END = date(2026, 2, 20)


@pytest.mark.parametrize("months", [0, 120, 240])
def test_the_operai_have_four_weeks(months: int) -> None:
    """Art. 81: 20 days at every seniority."""
    assert _RULES is not None
    assert _RULES.leave_rules is not None
    assert _RULES.leave_rules.annual_days(months, date(2026, 3, 1)) == 20


@pytest.mark.parametrize(
    ("months", "days"), [(0, 20), (119, 20), (120, 21), (191, 21), (192, 25)]
)
def test_the_impiegati_gain_days_with_seniority(months: int, days: int) -> None:
    """Art. 88: 20, 21 beyond 10 years, 25 beyond 16."""
    assert _RULES is not None
    rules = _RULES.leave_rules_by_category[WorkerCategory.IMPIEGATO]
    assert rules.annual_days(months, date(2026, 3, 1)) == Decimal(days)


def _first_day(
    category: WorkerCategory | None, earlier_days: int
) -> tuple[Decimal, bool]:
    assert _RULES is not None
    sick = (
        _RULES.sickness_rules
        if category is None
        else _RULES.sickness_rules_by_category[category]
    )
    assert sick is not None
    assert sick.cumulation is not None
    earlier = (
        ()
        if not earlier_days
        else (
            SicknessEpisode(
                "earlier",
                _END - timedelta(days=earlier_days - 1),
                _END,
            ),
        )
    )
    worker = SicknessWorker(
        seniority=SeniorityFact(60, _NEW.started_on, SenioritySource.PAYSLIP)
    )
    treatment = CumulativeTreatment(sick, sick.cumulation, _NEW, earlier, worker)
    assert (treatment.band.full_pay_days, treatment.band.comporto_days) == (180, 420)
    day = treatment.day(1, _NEW.started_on)
    return day.rate, day.beyond_comporto


_DAYS = [
    (0, (Decimal(1), False)),
    (180, (Decimal("0.5"), False)),
    (360, (Decimal(0), False)),
    (420, (Decimal(0), True)),
]


@pytest.mark.parametrize(
    ("earlier", "expected"), _DAYS, ids=["day-1", "day-181", "day-361", "day-421"]
)
def test_the_operai_six_months_in_full_six_at_half(
    earlier: int, expected: tuple[Decimal, bool]
) -> None:
    """Art. 77, on the net pay."""
    assert _RULES is not None
    assert _RULES.sickness_rules is not None
    assert _RULES.sickness_rules.net_basis
    assert _first_day(None, earlier) == expected


@pytest.mark.parametrize(
    ("earlier", "expected"), _DAYS, ids=["day-1", "day-181", "day-361", "day-421"]
)
def test_the_impiegati_six_months_in_full_six_at_half(
    earlier: int, expected: tuple[Decimal, bool]
) -> None:
    """Art. 93, on the gross pay."""
    assert _RULES is not None
    assert not _RULES.sickness_rules_by_category[WorkerCategory.IMPIEGATO].net_basis
    assert _first_day(WorkerCategory.IMPIEGATO, earlier) == expected


def test_six_months_without_sickness_restart_the_treatment() -> None:
    """Art. 77: "ex novo" after 6 months without absence and 12 after the full pay.

    360 days of sickness ended on 1 July 2025: the full pay ended in December
    2024, the new illness of March 2026 starts the treatment anew.
    """
    assert _RULES is not None
    sick = _RULES.sickness_rules
    assert sick is not None
    assert sick.cumulation is not None
    earlier = (SicknessEpisode("earlier", date(2024, 7, 7), date(2025, 7, 1)),)
    worker = SicknessWorker(
        seniority=SeniorityFact(60, _NEW.started_on, SenioritySource.PAYSLIP)
    )
    treatment = CumulativeTreatment(sick, sick.cumulation, _NEW, earlier, worker)
    assert treatment.day(1, _NEW.started_on).rate == Decimal(1)
