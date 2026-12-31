"""Payroll boundaries from the signed Funivie, UNSIC and Federcasa texts."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_FUNIVIE = "funivie-anef"
_UNSIC = "ooss-unsic-confsal"
_FEDERCASA = "federcasa"


def _decision(
    agreement: str, *episodes: SicknessEpisode, apprentice: bool = False
) -> CalculationDecision:
    """Return the last sickness decision for the month under test.

    Returns:
        The decision for the last declared episode.
    """
    employment: dict[str, Any] = {
        "level_code": "B1" if agreement == _FEDERCASA else "4",
        "category": WorkerCategory.IMPIEGATO,
    }
    if apprentice:
        employment["contract_type"] = Apprentice(
            62, programme_months=36, training_ends_on=date(2027, 12, 31)
        )
    result = run(
        "regular",
        episodes[-1].ended_on.month,
        ccnl=agreement,
        hired=date(2025 if apprentice else 2023, 1, 1),
        employment=employment,
        events=episodes,
    )
    return [
        decision for decision in result.decisions if decision.capability == "sickness"
    ][-1]


def _spell(month: int, index: int, *, serious: bool = False) -> SicknessEpisode:
    """Build a spell ending on the boundary day.

    Returns:
        A recognized spell ending on a working day in the test month.
    """
    last = (
        date(2026, 3, 3) + timedelta(days=index - 1)
        if month == 3
        else date(2026, month, 1)
    )
    return SicknessEpisode(
        "spell",
        last - timedelta(days=index - 1),
        last,
        inps_recognized=True,
        serious_illness=serious,
    )


@pytest.mark.census("funivie-anef")
@pytest.mark.parametrize(
    ("month", "index", "amount"),
    [
        (3, 1, "39.85"),
        (3, 4, "199.26"),
        (3, 21, "1315.13"),
        (7, 180, "79.70"),
        (7, 181, "0.00"),
    ],
)
def test_funivie_ordinary(month: int, index: int, amount: str) -> None:
    """Use 79.705 per day: half on the three waiting days, then full to day 180."""
    decision = _decision(_FUNIVIE, _spell(month, index))
    assert decision.amount == Decimal(amount)
    assert (decision.reason_code == "sickness_beyond_comporto") == (index == 181)


@pytest.mark.census("funivie-anef")
def test_funivie_apprentice_first_day() -> None:
    """An apprentice receives the full daily quota of 77.78, not half."""
    assert _decision(_FUNIVIE, _spell(3, 1), apprentice=True).amount == Decimal("77.78")


@pytest.mark.census("ooss-unsic-confsal")
@pytest.mark.parametrize(
    ("month", "index", "amount"),
    [
        (3, 1, "72.39"),
        (3, 4, "267.54"),
        (3, 20, "922.45"),
        (3, 21, "989.62"),
        (7, 180, "67.17"),
        (7, 181, "0.00"),
        (9, 200, "0.00"),
        (9, 201, "0.00"),
    ],
)
def test_unsic_ordinary(month: int, index: int, amount: str) -> None:
    """At 72.387 per day, waiting is full; day four adds 36.20 INPS and 14.19 top-up."""
    decision = _decision(_UNSIC, _spell(month, index))
    assert decision.amount == Decimal(amount)
    assert (decision.reason_code == "sickness_beyond_comporto") == (index == 201)


@pytest.mark.census("ooss-unsic-confsal")
@pytest.mark.parametrize(("count", "amount"), [(4, "72.39"), (5, "0.00")])
def test_unsic_waiting_event_cap(count: int, amount: str) -> None:
    """The fourth event still gets one daily quota and the fifth gets nothing."""
    days = [date(2026, 3, day) for day in (2, 4, 6, 9, 11)][:count]
    episodes = tuple(
        SicknessEpisode(str(day), day, day, short_absence_exempt=False) for day in days
    )
    assert _decision(_UNSIC, *episodes).amount == Decimal(amount)


@pytest.mark.census("ooss-unsic-confsal")
@pytest.mark.parametrize("certification", ["hospital", "serious"])
def test_unsic_certified_fifth_event(certification: str) -> None:
    """Art. 51 II: the fifth event pays 72.38 after monthly rounding.

    Base 1,863.44 and seniority 18.63, each prorated over 26: the first
    four days are 286.68 + 2.87; five are 358.35 + 3.58. The difference
    is 72.38, instead of zero without the certified exception.
    """
    earlier = tuple(
        SicknessEpisode(str(day), day, day, short_absence_exempt=False)
        for day in (date(2026, 3, n) for n in (2, 4, 6, 9))
    )
    start = date(2026, 3, 11)
    protected = SicknessEpisode(
        "protected",
        start,
        start,
        hospital_stays=((start, start),) if certification == "hospital" else (),
        serious_illness=certification == "serious",
        inps_recognized=True,
    )
    assert _decision(_UNSIC, *earlier, protected).amount == Decimal("72.38")


@pytest.mark.census("ooss-unsic-confsal")
def test_unsic_apprentice_first_day() -> None:
    """The apprentice also receives their full daily quota of 66.73."""
    assert _decision(_UNSIC, _spell(3, 1), apprentice=True).amount == Decimal("66.73")


@pytest.mark.census("federcasa")
@pytest.mark.parametrize(
    ("month", "index", "amount"),
    [
        (3, 1, "81.68"),
        (3, 4, "326.73"),
        (3, 21, "1470.24"),
        (12, 360, "81.68"),
        (12, 361, "0.00"),
        (6, 720, "81.68"),
        (6, 721, "57.18"),
        (12, 900, "57.18"),
        (12, 901, "0.00"),
    ],
)
def test_federcasa_pay_and_protection(month: int, index: int, amount: str) -> None:
    """Use 81.68 at full rate, 57.18 at 70%, and no integration after protection."""
    decision = _decision(_FEDERCASA, _spell(month, index, serious=index >= 720))
    assert decision.amount == Decimal(amount)
    assert (decision.reason_code == "sickness_beyond_comporto") == (index in {361, 901})
