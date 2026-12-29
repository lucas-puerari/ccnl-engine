"""Edilizia PMI Confapi Aniem: time supplements and trasferta by category.

March 2026.  Level 3 operaio, 173 hours: minimo 1,414.38, contingenza
520.00, an hour of 1,934.38 / 173 = 11.181387 without the EDR (Art. 19 on
Art. 24 point 3); 10 night hours at 28%: 31.31.  Level 7 impiegato hired in
2020: three scatti, 41.82; 10 night hours at 34% (Art. 54) on Art. 45
items 1-6, 8, 9, the scatti in, the EDR out: (2,175.96 + 535.12 + 41.82) /
173 x 0.34 x 10 = 54.10.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import NightShiftEvent, TravelAllowanceEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.legal_scenario

_CCNL = "edilizia-pmi-confapi-aniem"
_DAY = date(2026, 3, 1)
_NIGHT = NightShiftEvent(date(2026, 3, 10), hours=Decimal(10))


def _march(
    level: str, category: WorkerCategory, event: WorkEvent, hours: Decimal | None
) -> PeriodResult:
    employment = Employment(
        ccnl_id=_CCNL,
        level_code=level,
        category=category,
        seniority=SeniorityFact.since(
            date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        roles=frozenset(),
    )
    return regular_period(
        employment=employment,
        month=3,
        current_year=employment_only(),
        ordinary_hours_worked=None if hours is None else ContributableHours(hours),
        events=(event,),
    )


def _item(result: PeriodResult, prefix: str) -> Decimal:
    (item,) = [i for i in result.pay_items if i.item_id.startswith(prefix)]
    return item.amount


def test_the_night_hours_of_an_operaio() -> None:
    """28% of 11.181387 on 10 hours; riposi 95.75 on the 173 hours."""
    result = _march("3", WorkerCategory.OPERAIO, _NIGHT, Decimal(173))

    assert _item(result, "2026-03-regular_evt0") == Decimal("31.31")
    assert _item(result, "riposi_annui_") == Decimal("95.75")


def test_the_night_hours_of_an_impiegato_take_the_scatti() -> None:
    """34% of the hour with the scatti and without the EDR."""
    result = _march("7", WorkerCategory.IMPIEGATO, _NIGHT, None)

    assert _item(result, "seniority_") == Decimal("41.82")
    assert _item(result, "2026-03-regular_evt0") == Decimal("54.10")


def _rates(category: WorkerCategory) -> dict[str, Decimal]:
    rules = load_ccnl(_CCNL).work_rules
    assert rules is not None
    supplements = rules.time_supplements
    assert supplements is not None
    return {
        f"{b.work}{'' if b.role is None else ':' + b.role}": b.rate.value_at(_DAY)
        for b in supplements.supplement_bands
        if not b.categories or category in b.categories
    } | {
        "ot:" + ",".join(b.applies_to_kinds): b.rate.value_at(_DAY)
        for b in supplements.overtime_bands
        if not b.categories or category in b.categories
    }


def test_the_operai_percentages_of_art_19() -> None:
    """Art. 19, the Saturday of Art. 5, the part time of Art. 96 bis."""
    assert _rates(WorkerCategory.OPERAIO) == {
        "holiday": Decimal("0.45"),
        "night": Decimal("0.28"),
        "night:guardiano": Decimal("0.08"),
        "night:notturno_continuativo": Decimal("0.16"),
        "day_shift": Decimal("0.09"),
        "night_shift": Decimal("0.12"),
        "night_holiday": Decimal("0.50"),
        "holiday_compensatory_rest": Decimal("0.08"),
        "ot:weekday": Decimal("0.35"),
        "ot:night": Decimal("0.40"),
        "ot:holiday": Decimal("0.55"),
        "ot:night_holiday": Decimal("0.70"),
        "rest_day": Decimal("0.45"),
        "saturday_sixth_day": Decimal("0.08"),
        "ot:supplementare": Decimal("0.20"),
        "ot:elastica_aumento": Decimal("0.20"),
        "ot:elastica_collocazione": Decimal("0.10"),
    }


@pytest.mark.parametrize("category", [WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO])
def test_the_impiegati_percentages_of_art_54(category: WorkerCategory) -> None:
    """Lett. a-h of Art. 54; the role bands of the operai apply to no category."""
    assert _rates(category) == {
        "holiday": Decimal("0.45"),
        "night": Decimal("0.34"),
        "night_shift": Decimal("0.10"),
        "night_holiday": Decimal("0.50"),
        "ot:weekday": Decimal("0.35"),
        "ot:night": Decimal("0.47"),
        "ot:holiday": Decimal("0.55"),
        "ot:night_holiday": Decimal("0.70"),
        "saturday_sixth_day": Decimal("0.08"),
        "ot:supplementare": Decimal("0.20"),
        "ot:elastica_aumento": Decimal("0.20"),
        "ot:elastica_collocazione": Decimal("0.10"),
    }


@pytest.mark.census("edilizia-pmi-confapi-aniem")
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
            "8.95",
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
    """Art. 21 A and Art. 56.

    Operaio, 8 hours away without an overnight stay: 11.181387 x 10% x 8 =
    8.95; nothing with one.  Impiegato: 15% of 120 of board and lodging,
    18.00; of 30 of meals of a whole day away, 4.50.
    """
    result = _march(level, category, event, hours)

    assert _item(result, "2026-03-regular_evt0") == Decimal(amount)
