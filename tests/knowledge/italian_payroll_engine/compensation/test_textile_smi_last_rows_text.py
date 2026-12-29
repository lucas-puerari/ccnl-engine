"""Signed 2022 CCNL arts. 33 (p. 50), 91 (p. 95), 44 B (p. 66).

Level 3 in 2026 has monthly ERN EUR 1,853.17 (renewal p. 37).
The holiday quota is 1,853.17 / 26 = EUR 71.28. November 2026 pays
1 November (Sunday), not 4 November (Wednesday). Eight ordinary night
hours at art. 39's 44% and art. 45's 173 divisor pay only the premium:
1,853.17 / 173 * 8 * 0.44 = EUR 37.71 (not EUR 38.89).
"""

from dataclasses import replace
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
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NightShiftEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _holiday(month: int, subsector: str | None) -> Decimal:
    result = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=month,
        employer=replace(EMPLOYER, subsector=subsector),
    )
    return sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith("sunday_holiday_")
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("month", "subsector", "quota"),
    [
        (11, "abbigliamento", "71.28"),
        (11, "retail_distribution", "71.28"),
        (8, "retail_distribution", "0"),
        (8, "abbigliamento", "71.28"),
        (8, "magliecalze", "71.28"),
        (8, "cappello", "71.28"),
        (8, "berretto", "71.28"),
        (8, "cappello_di_paglia", "71.28"),
        (8, "copertoni_e_tende", "71.28"),
        (8, None, "71.28"),
    ],
)
def test_transferred_holiday(month: int, subsector: str | None, quota: str) -> None:
    """Art. 33 absorbs 4 November; 1 November still pays its Sunday quota."""
    assert _holiday(month, subsector) == Decimal(quota)


def test_unlisted_subsector_is_refused() -> None:
    """The employer must choose a subsector named by the agreement."""
    with pytest.raises(InvalidInputError, match=r"EmployerProfile\.subsector"):
        _holiday(8, "unknown_sector")


def test_subsector_selection_leaves_unrestricted_clauses_unchanged() -> None:
    """No subsector restriction changes the paid holiday list by default."""
    work = load_ccnl("tessile-smi").work_rules
    assert work is not None
    clause = work.sunday_holidays
    assert clause is not None
    assert clause.for_subsector(None) is clause
    unrestricted = clause.model_copy(update={"subsector_only_holidays": {}})
    assert unrestricted.for_subsector("retail_distribution") is unrestricted
    assert clause.for_subsector("abbigliamento").holidays == clause.holidays
    assert "08-15" not in clause.for_subsector("retail_distribution").holidays


def test_november_fourth_has_no_separate_quota() -> None:
    """Art. 33: the single November quota is for All Saints, not the fourth."""
    result = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=11,
    )
    holiday = [
        decision
        for decision in result.decisions
        if decision.capability == "sunday_holiday"
        and decision.amount is not None
        and decision.amount > 0
    ]
    assert len(holiday) == 1
    assert holiday[0].inputs["days"] == "2026-11-01"


def test_scheduled_night_absence() -> None:
    """Art. 44 B pays an already-programmed premium during paid sickness.

    The employer states eight planned night hours, not eight hours actually
    worked; the sickness payment does not consume that premium.
    """
    day = date(2026, 3, 10)
    night = NightShiftEvent(day, hours=Decimal(8))
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="tessile-smi",
                level_code="3",
                category=WorkerCategory.IMPIEGATO,
                roles=frozenset(),
                contract_type=Permanent(),
                seniority=SeniorityFact.since(
                    date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                regione="IT-25",
                comune_belfiore="A005",
                events=(SicknessEpisode("sick", day, day), night),
            ),
        )
    )
    assert any(item.kind == "sickness_item" for item in result.pay_items)
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.kind == "night_holiday_shift_earning"
        ),
        Decimal(0),
    ) == Decimal("37.71")
