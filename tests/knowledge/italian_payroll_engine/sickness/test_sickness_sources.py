"""Signed bands, hospital exclusions and statutory-only payroll cases."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision


def _decision(
    agreement: str,
    level: str,
    category: WorkerCategory,
    day: int,
    *,
    apprentice: bool = False,
    in_hospital: bool = False,
    earlier: tuple[SicknessEpisode, ...] = (),
) -> CalculationDecision:
    """Return the signed sickness decision on the tested payroll.

    Returns:
        The sole sickness decision.
    """
    end = date(2026, 3, 3) + timedelta(days=day - 1) if day < 30 else date(2026, 7, 1)
    worker: dict[str, Any] = {"level_code": level, "category": category}
    if apprentice:
        worker["contract_type"] = Apprentice(
            62, programme_months=36, training_ends_on=date(2027, 12, 31)
        )
    episode = SicknessEpisode(
        "spell",
        end - timedelta(days=day - 1),
        end,
        hospital_stays=((end, end),) if in_hospital else (),
        inps_recognized=True,
        inps_base=InpsSicknessBase(
            theoretical_pay=Decimal(2400), recurring_annual=Decimal(0)
        ),
    )
    opening = PeriodState.zero()
    result = run(
        "regular",
        end.month,
        ccnl=agreement,
        hired=date(2025 if apprentice else 2023, 1, 1),
        employment=worker,
        events=(episode,),
        opening=replace(
            opening, accrual=replace(opening.accrual, sickness_episodes=earlier)
        ),
    )
    (decision,) = [item for item in result.decisions if item.capability == "sickness"]
    return decision


@pytest.mark.census("fiori-recisi-ancef")
@pytest.mark.parametrize(
    ("day", "amount"),
    [
        (1, "64.57"),
        (4, "242.16"),
        (20, "987.05"),
        (21, "1051.62"),
        (180, "64.57"),
        (181, "0.00"),
    ],
)
def test_fiori_ordinary(day: int, amount: str) -> None:
    """At 64.5775 per day, waiting is full, then 48.43, then 64.58 until day 180."""
    decision = _decision("fiori-recisi-ancef", "4", WorkerCategory.IMPIEGATO, day)
    assert decision.amount == Decimal(amount)
    assert (decision.reason_code == "sickness_beyond_comporto") == (day == 181)


@pytest.mark.census("fiori-recisi-ancef")
def test_fiori_apprentice_statutory_only() -> None:
    """No employer waiting pay or top-up: four days post only 46.67 from INPS."""
    decision = _decision(
        "fiori-recisi-ancef", "4", WorkerCategory.IMPIEGATO, 4, apprentice=True
    )
    assert decision.amount == decision.inputs["inps_indemnity"] == Decimal("46.67")


@pytest.mark.census("grafica-editoria-aieg")
@pytest.mark.parametrize(
    ("day", "in_hospital", "amount"),
    [
        (270, False, "65.94"),
        (271, False, "32.97"),
        (271, True, "65.94"),
        (456, False, "0.00"),
        (456, True, "32.97"),
    ],
)
def test_grafica_hospital_pauses_both_counts(
    day: int, in_hospital: bool, amount: str
) -> None:
    """The first 90 days and then the distinct hospital day pause both clocks."""
    decision = _decision(
        "grafica-editoria-aieg",
        "D1",
        WorkerCategory.OPERAIO,
        day,
        in_hospital=in_hospital,
    )
    assert decision.amount == Decimal(amount)
    assert (decision.reason_code == "sickness_beyond_comporto") == (
        day == 456 and not in_hospital
    )


@pytest.mark.census("grafica-editoria-aieg")
@pytest.mark.parametrize(
    ("lengths", "amount"),
    [
        ((30, 30, 30, 30, 30, 20, 3, 3, 3), "64.46"),
        ((30, 30, 30, 30, 30, 17, 3, 3, 3, 3), "32.23"),
    ],
)
def test_grafica_fifth_short_absence_doubles(
    lengths: tuple[int, ...], amount: str
) -> None:
    """After 179 ordinary days, the fifth eligible short event reaches 181."""
    first = date(2024, 1, 1)
    earlier = []
    for days in lengths:
        last = first + timedelta(days=days - 1)
        earlier.append(SicknessEpisode(str(first), first, last, hospital_stays=()))
        first = last + timedelta(days=2)
    decision = _decision(
        "grafica-editoria-aieg", "D1", WorkerCategory.OPERAIO, 1, earlier=tuple(earlier)
    )
    assert decision.amount == Decimal(amount)


@pytest.mark.census("sistemazioni-idraulico-forestali-operai")
@pytest.mark.parametrize(
    ("day", "amount"),
    [(1, "0.00"), (4, "28.30"), (21, "433.92"), (180, "37.73"), (181, "0.00")],
)
def test_forestali_statutory_only_in_payroll(day: int, amount: str) -> None:
    """The bundle posts only INPS: zero waiting and 50%, then 66.66% of 56.60."""
    decision = _decision(
        "sistemazioni-idraulico-forestali-operai", "O3", WorkerCategory.OPERAIO, day
    )
    assert decision.amount == decision.inputs["inps_indemnity"] == Decimal(amount)
    assert (decision.reason_code == "sickness_beyond_comporto") == (day == 181)
