"""Research bodies: CCNL 18 January 2024 pp. 32-33, 38, 148, 156.

Research agreement of 21 February 2002, art. 6 c. 14 (p. 32), art. 17
cc. 1, 3, 9 (pp. 66-67). Monthly pay of level VI in March 2026 is
EUR 2,170.13; five unpaid days cost 5/30 of that, EUR 361.69.
Nine months of sickness are 270 days, three more 90 and six more 180.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("enti-ricerca-aran")

_ID = "enti-ricerca-aran"
_START = date(2026, 3, 2)


def _run(
    *events: AbsenceEvent | SicknessEpisode, period: EmploymentPeriod | None = None
) -> PeriodResult:
    if period is not None:
        return commercio_run(
            *events,
            ccnl_id=_ID,
            level_code="VI",
            category=WorkerCategory.IMPIEGATO,
            employment_period=period,
        )
    return commercio_run(
        *events,
        ccnl_id=_ID,
        level_code="VI",
        category=WorkerCategory.IMPIEGATO,
    )


def test_sanction_withholds_five_days_of_salary() -> None:
    """Art. 24 c. 1(d-e): five days of the ordered suspension have no pay."""
    sanction = AbsenceEvent(
        _START,
        Decimal(5),
        hourly_rate=Decimal("72.338"),
        end_date=date(2026, 3, 6),
        working_days=5,
        reason="disciplinary_suspension",
        no_pay_due=True,
        suspends_accrual=False,
    )
    result = _run(sanction)
    deduction = sum(
        (item.amount for item in result.pay_items if item.kind == "absence_deduction"),
        Decimal(0),
    )
    assert _run().period_gross == Decimal("2170.13")
    assert deduction == Decimal("361.69")


def _treatment(earlier_days: int, *, therapy: bool = False) -> tuple[Decimal, bool]:
    ccnl = load_ccnl(_ID)
    assert ccnl.work_rules is not None
    rules = ccnl.work_rules.sickness_rules
    assert rules is not None
    assert rules.cumulation is not None
    earlier = (
        (
            SicknessEpisode(
                "previous",
                date(2024, 6, 1),
                date(2024, 6, 1) + timedelta(days=earlier_days - 1),
            ),
        )
        if earlier_days
        else ()
    )
    episode = SicknessEpisode(
        "current",
        _START,
        _START,
        excluded_comporto_days=(_START,) if therapy else None,
        serious_illness=therapy,
    )
    worker = SicknessWorker(
        seniority=SeniorityFact(72, _START, SenioritySource.PAYSLIP)
    )
    day = CumulativeTreatment(rules, rules.cumulation, episode, earlier, worker).day(
        1, _START
    )
    return day.rate, day.beyond_comporto


def test_eighteen_month_comporto_in_previous_three_years() -> None:
    """Art. 17 cc. 1, 9, pp. 66-67: 270 full, 90 at 90%, 180 at 50%."""
    for earlier, expected in (
        (0, (Decimal(1), False)),
        (269, (Decimal(1), False)),
        (270, (Decimal("0.9"), False)),
        (360, (Decimal("0.5"), False)),
        (539, (Decimal("0.5"), False)),
        (540, (Decimal(0), True)),
    ):
        assert _treatment(earlier) == expected


def test_certified_therapy_keeps_full_pay_outside_comporto() -> None:
    """Art. 17 c. 3 p. 66: therapy day after 540 counted days stays paid."""
    assert _treatment(540, therapy=True) == (Decimal(1), False)


def test_severe_pathology_preserves_caller_supplied_accessory_pay() -> None:
    """Art. 17 c. 3 p. 66: EUR 120 of certified accessory stays in full pay."""
    accessory = IndividualElement("certified_accessory", Decimal(120))
    illness = SicknessEpisode(
        "treatment",
        _START,
        date(2026, 3, 3),
        serious_illness=True,
        excluded_comporto_days=(_START, date(2026, 3, 3)),
    )
    # The body supplies the certified accessory amount; the engine holds it.
    result = commercio_run(
        illness,
        ccnl_id=_ID,
        level_code="VI",
        category=WorkerCategory.IMPIEGATO,
        individual_elements=(accessory,),
    )
    worked = commercio_run(
        ccnl_id=_ID,
        level_code="VI",
        category=WorkerCategory.IMPIEGATO,
        individual_elements=(accessory,),
    )
    off = sum(
        (i.amount for i in result.pay_items if i.kind == "absence_deduction"),
        Decimal(0),
    )
    paid = sum(
        (i.amount for i in result.pay_items if i.kind == "sickness_item"),
        Decimal(0),
    )
    assert off == paid == Decimal("152.68")  # 2 x (2170.13 + 120) / 30
    assert worked.period_gross == Decimal("2290.13")
    assert result.contribution_breakdown == worked.contribution_breakdown


def test_sickness_during_research_probation_is_paid_like_other_sickness() -> None:
    """Art. 124 cc. 3, 5 p. 148: the first six months retain sickness pay."""
    period = EmploymentPeriod(date(2026, 1, 1), probation_until=date(2026, 4, 1))
    episode = SicknessEpisode("probation", _START, date(2026, 3, 3))
    sick = _run(episode, period=period)
    off = sum(
        (i.amount for i in sick.pay_items if i.kind == "absence_deduction"), Decimal(0)
    )
    paid = sum(
        (i.amount for i in sick.pay_items if i.kind == "sickness_item"), Decimal(0)
    )
    assert off == paid == Decimal("144.68")  # 2 x 2170.13 / 30, daily rounded
    assert sick.contribution_breakdown == _run(period=period).contribution_breakdown


def test_sickness_does_not_reduce_leave_accrual() -> None:
    """Art. 6 c. 14 p. 32: illness of the whole month preserves ferie."""
    episode = SicknessEpisode("month", date(2026, 3, 1), date(2026, 3, 31))
    worked, sick = _run(), _run(episode)
    assert sick.closing_state.accrual.leave == worked.closing_state.accrual.leave
    assert sick.closing_state.accrual.extra_month_windows == (
        worked.closing_state.accrual.extra_month_windows
    )
