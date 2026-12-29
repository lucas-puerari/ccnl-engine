"""Operai and impiegati of the Edilizia artigianato CCNL (CNA).

CCNL of 20 May 2025 (FENEAL text of 22 December 2025).  The operai are paid
by the hour (Art. 25 point 1, Art. 14: the monthly elements over 173), with
the 4.95% riposi annui of Art. 7 in cash and the 18.5% of Art. 21 accrued
with the Cassa Edile, 14.20% of the base withheld from the net (Allegato B);
both on the paga base and the ex contingenza (Art. 25 point 3), not on the
EDR.  The impiegati are paid 14 months (Art. 63 and 64), the operai 12.

March 2026.  Level 3 operaio, 173 hours: minimo 1,426.72, contingenza
517.85; base 1,944.57, riposi 96.26, Cassa Edile 359.75, accrual 276.13;
10 night hours at 28% (Art. 22): 1,944.57 / 173 x 0.28 x 10 = 31.47.
Level 7 impiegato hired in January 2020: three scatti of 16.73 = 50.19; 10
night hours at 34% (Art. 57) on Art. 48 nn. 1-4, 7 (the scatti, in the numbers
of the signed text, CNEL 224212 p. 68) and 8, without the EDR:
(2,218.96 + 534.28 + 50.19) / 173 x 0.34 x 10 = 55.10.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.category_months.rules import (
    with_category_months,
)
from italian_payroll_engine.events import (
    NightShiftEvent,
    SicknessEpisode,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.working_time.travel.share.models import TravelDailyShare
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = [
    pytest.mark.legal_scenario,
    pytest.mark.census("edilizia-artigianato-cna"),
]

_CCNL = "edilizia-artigianato-cna"
_HIRED = date(2020, 1, 1)


def _march(
    level: str, category: WorkerCategory, hours: Decimal | None = None
) -> PeriodResult:
    employment = Employment(
        ccnl_id=_CCNL,
        level_code=level,
        category=category,
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        roles=frozenset(),
    )
    return regular_period(
        employment=employment,
        month=3,
        current_year=employment_only(),
        ordinary_hours_worked=None if hours is None else ContributableHours(hours),
        events=(NightShiftEvent(date(2026, 3, 10), hours=Decimal(10)),),
    )


def _item(result: PeriodResult, prefix: str) -> Decimal:
    (item,) = [i for i in result.pay_items if i.item_id.startswith(prefix)]
    return item.amount


def test_operaio_is_paid_the_riposi_and_the_cassa_edile() -> None:
    """173 hours: riposi 96.26, Cassa Edile 359.75, accrual 276.13."""
    result = _march("3", WorkerCategory.OPERAIO, Decimal(173))

    assert _item(result, "base_salary_") == Decimal("1426.72")
    assert _item(result, "riposi_annui_") == Decimal("96.26")
    assert _item(result, "cassa_edile_2") == Decimal("359.75")
    assert _item(result, "cassa_edile_accrual_") == Decimal("276.13")
    assert _item(result, "2026-03-regular_evt0") == Decimal("31.47")


def test_impiegato_night_base_counts_the_scatti() -> None:
    """Art. 57 names n. 7 of art. 48: the scatti are in the hour."""
    result = _march("7", WorkerCategory.IMPIEGATO)

    assert _item(result, "seniority_") == Decimal("50.19")
    assert _item(result, "2026-03-regular_evt0") == Decimal("55.10")
    assert not [i for i in result.pay_items if i.item_id.startswith("cassa_edile")]


@pytest.mark.parametrize(
    ("category", "rate"),
    [
        (WorkerCategory.OPERAIO, Decimal("0.40")),
        (WorkerCategory.IMPIEGATO, Decimal("0.47")),
    ],
    ids=["operaio", "impiegato"],
)
def test_night_overtime_by_category(category: WorkerCategory, rate: Decimal) -> None:
    """Art. 22 voce 9 for the operai, Art. 57 for the impiegati."""
    rules = load_ccnl(_CCNL).work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    (band,) = [
        b
        for b in rules.time_supplements.overtime_bands
        if "night" in b.applies_to_kinds and category in b.categories
    ]
    assert band.rate.value_at(date(2026, 3, 1)) == rate


@pytest.mark.parametrize(
    ("category", "months"),
    [
        (WorkerCategory.OPERAIO, Decimal(12)),
        (WorkerCategory.IMPIEGATO, Decimal(14)),
        (WorkerCategory.QUADRO, Decimal(14)),
    ],
    ids=["operaio", "impiegato", "quadro"],
)
def test_monthly_payments_by_category(
    category: WorkerCategory, months: Decimal
) -> None:
    """Tredicesima and premio annuo for the impiegati; the operai via the Cassa."""
    ccnl = with_category_months(load_ccnl(_CCNL), category)

    assert ccnl.parameters.additional_months.value_at(date(2026, 3, 1)) == months


def _november(
    level: str, category: WorkerCategory, hours: Decimal | None
) -> PeriodResult:
    employment = Employment(
        ccnl_id=_CCNL,
        level_code=level,
        category=category,
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        roles=frozenset(),
    )
    return regular_period(
        employment=employment,
        month=11,
        current_year=employment_only(),
        ordinary_hours_worked=None if hours is None else ContributableHours(hours),
    )


def test_impiegato_is_paid_the_sunday_holiday_and_the_fourth_of_november() -> None:
    """1 November 2026 is a Sunday: Art. 61 and Art. 47 B pay 1/25 each.

    2,218.96 + 50.19 + 534.28 + 10.33 = 2,813.76; / 25 = 112.55.
    """
    result = _november("7", WorkerCategory.IMPIEGATO, None)

    assert _item(result, "sunday_holiday_") == Decimal("112.55")
    assert _item(result, "ex_november_fourth_") == Decimal("112.55")
    assert not result.limitations


def test_operaio_paid_by_the_hour_takes_no_sunday_quota() -> None:
    """Art. 20: the holidays of the operai are the hours of their treatment."""
    result = _november("3", WorkerCategory.OPERAIO, Decimal(160))

    assert not [
        i
        for i in result.pay_items
        if i.item_id.startswith(("sunday_holiday_", "ex_november_fourth_"))
    ]
    assert not result.limitations


def test_operaio_sickness_is_the_hourly_integration_of_art_27() -> None:
    """12 days from Monday 9 March 2026, 120 hours worked.

    Hourly base (1,426.72 + 517.85) / 173 = 11.2403; a day is 40 / 6 hours:
    74.935.  Days 1-3 of an illness of more than 6 days: 3 x 74.935 x
    0.5495 = 123.53; days 4-12 paid by the INPS, Sundays out (8 days): 8 x
    74.935 x 0.3795 = 227.50.
    """
    episode = SicknessEpisode(
        episode_id="e1", started_on=date(2026, 3, 9), ended_on=date(2026, 3, 20)
    )
    employment = Employment(
        ccnl_id=_CCNL,
        level_code="3",
        category=WorkerCategory.OPERAIO,
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        roles=frozenset(),
    )
    result = regular_period(
        employment=employment,
        month=3,
        current_year=employment_only(),
        ordinary_hours_worked=ContributableHours(Decimal(120)),
        events=(episode,),
    )

    assert _item(result, "2026-03-regular_evt0_crnz") == Decimal("123.53")
    assert _item(result, "2026-03-regular_evt0_intg") == Decimal("227.50")


@pytest.mark.parametrize(
    ("months", "single", "comporto", "rates"),
    [
        (12, 183, 274, (None, None)),
        (48, 274, 365, (Decimal("0.5"), None)),
        (80, 365, 456, (Decimal("0.75"), Decimal("0.5"))),
    ],
    ids=["two_years", "six_years", "above_six"],
)
def test_impiegato_sickness_bands_of_art_66(
    months: int, single: int, comporto: int, rates: tuple[Decimal | None, ...]
) -> None:
    """6 months in full; 9 with 3 at 50%; 12 with 3 at 75% and 3 at 50%."""
    rules = load_ccnl(_CCNL).work_rules
    assert rules is not None
    cumulation = rules.sickness_rules_by_category[WorkerCategory.IMPIEGATO].cumulation
    assert cumulation is not None
    band = cumulation.band_of(months)

    assert band.full_pay_days == 183
    assert band.single_comporto_days == single
    assert band.comporto_days == comporto
    assert (band.step_rate(200), band.step_rate(300)) == rates


@pytest.mark.parametrize(
    ("level", "category", "hours", "event", "amount"),
    [
        (
            "3",
            WorkerCategory.OPERAIO,
            Decimal(173),
            TravelAllowanceEvent(
                date(2026, 3, 10),
                1,
                True,
                "none",
                overnight=False,
                worked_hours=Decimal(8),
            ),
            "8.99",
        ),
        (
            "3",
            WorkerCategory.OPERAIO,
            Decimal(173),
            TravelAllowanceEvent(date(2026, 3, 10), 1, True, "both", overnight=True),
            "0.00",
        ),
        (
            "7",
            WorkerCategory.IMPIEGATO,
            None,
            TravelAllowanceEvent(
                date(2026, 3, 10),
                1,
                True,
                "both",
                overnight=True,
                documented_expenses=Decimal(120),
            ),
            "18.00",
        ),
        (
            "7",
            WorkerCategory.IMPIEGATO,
            None,
            TravelAllowanceEvent(
                date(2026, 3, 10),
                1,
                True,
                "one",
                overnight=False,
                documented_expenses=Decimal(30),
            ),
            "4.50",
        ),
    ],
    ids=[
        "operaio_day_trip",
        "operaio_overnight",
        "impiegato_overnight",
        "impiegato_day",
    ],
)
def test_trasferta(
    level: str,
    category: WorkerCategory,
    hours: Decimal | None,
    event: TravelAllowanceEvent,
    amount: str,
) -> None:
    """Art. 24 A and Art. 58.

    Operaio, 8 hours away without an overnight stay: 1,944.57 / 173 x 10% x
    8 = 8.99; nothing with one.  Impiegato: 15% of 120 of board and lodging,
    18.00; of 30 of meals of a whole day away, 4.50.
    """
    employment = Employment(
        ccnl_id=_CCNL,
        level_code=level,
        category=category,
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        roles=frozenset(),
    )
    result = regular_period(
        employment=employment,
        month=3,
        current_year=employment_only(),
        ordinary_hours_worked=None if hours is None else ContributableHours(hours),
        events=(event,),
    )

    assert _item(result, "2026-03-regular_evt0") == Decimal(amount)


def test_a_diaria_of_day_trips_only_needs_their_hourly_share() -> None:
    """No diaria on an overnight stay leaves the day trips to the hourly share."""
    with pytest.raises(ValidationError, match="day trips only"):
        TravelDailyShare(rate=Decimal("0.10"), base="pay", overnight_pays_none=True)
