"""Sickness and maternity in a year-plan month with no days worked."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Headcount,
    PayrollEngine,
    PeriodFacts,
)
from italian_payroll_engine.event.allocation.stretch.services import MEAN_PAY
from italian_payroll_engine.events import MaternityLeaveEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentChange,
    PeriodState,
    WeeklyHours,
    WorkerCategory,
)
from tests.integration.italian_payroll_engine.year.change.test_services import (
    _EMPLOYMENT,
)


@pytest.mark.parametrize(
    ("agreement", "levels", "hours", "sickness", "maternity"),
    [
        (
            "commercio-confcommercio",
            ("4", "3"),
            40,
            {"abs": "838.47", "inps": "349.37", "intg": "136.91", "crnz": "139.74"},
            {"abs": "1011.16", "inps": "943.74"},
        ),
        (
            "edilizia-ance-impiegati",
            ("3", "4"),
            35,
            {"abs": "916.55", "intg": "733.24", "crnz": "183.31"},
            {"abs": "932.85", "inps": "855.82", "intg": "77.03"},
        ),
        (
            "aziende-termali-federterme",
            ("4", "3"),
            35,
            {"abs": "746.03", "inps": "298.41", "intg": "266.15", "crnz": "149.21"},
            {"abs": "764.19", "inps": "702.43"},
        ),
    ],
)
def test_a_month_of_sickness_and_maternity_beside_a_promotion(
    agreement: str,
    levels: tuple[str, str],
    hours: int,
    sickness: dict[str, str],
    maternity: dict[str, str],
) -> None:
    """Use each stretch's own chain, even though neither has days worked.

    Commercio: 12/26 of 1,816.68 and 13/26 of 2,022.31. ANCE: 80/173
    of 1,982.05 and 88/173 of 1,833.90. Termali: 80/173.33 of 1,616.38
    and 88/173.33 of 1,505.20. The closing part-time chains already include
    35/40. The deductions round on each component, not on the total.
    """
    first, middle, change, last = (date(2026, 11, d) for d in (1, 15, 16, 30))
    plan = CompetenceYearPlan(
        year=2026,
        employment=replace(
            _EMPLOYMENT,
            ccnl_id=agreement,
            level_code=levels[0],
            category=WorkerCategory.IMPIEGATO,
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
        opening_state=PeriodState.zero(),
        employment_changes=(
            EmploymentChange(
                change, level_code=levels[1], weekly_hours=WeeklyHours(Decimal(hours))
            ),
        ),
        periods={
            11: PeriodFacts(
                events=(
                    SicknessEpisode("s", first, middle),
                    MaternityLeaveEvent(change, last),
                )
            )
        },
    )
    year = PayrollEngine.bundled().calculate_competence_year(plan)
    (november,) = (
        r for r in year.period_results if r.payment_date == date(2026, 11, 28)
    )

    expected = {
        f"{i}_{line}": Decimal(value)
        for i, episode in enumerate((sickness, maternity))
        for line, value in episode.items()
    }
    assert {
        item.item_id.partition("_evt")[2]: item.amount
        for item in november.pay_items
        if "_evt" in item.item_id
    } == expected
    assert MEAN_PAY not in {issue.code for issue in november.issues}
