"""Injury pay from UNSIC Art. 53, Maritime Agencies Art. 32 and CAI Art. 27."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_HIRED = date(2025, 1, 1)
_PERMANENT = Permanent()
_MARCH = WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13))
_DAY_91 = WorkInjuryEvent(date(2025, 12, 31), date(2026, 4, 1))


def _injury(
    ccnl_id: str,
    category: WorkerCategory,
    event: WorkInjuryEvent,
    *,
    contract: Apprentice | Permanent = _PERMANENT,
    level: str = "4",
) -> CalculationDecision:
    """Run the month in which the injury ends.

    Returns:
        The decision showing the amounts due in that month.
    """
    result = regular_period(
        month=event.ended_on.month,
        employment=Employment(
            ccnl_id=ccnl_id,
            level_code=level,
            category=category,
            contract_type=contract,
            employment_period=EmploymentPeriod(_HIRED, None),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
            roles=frozenset(),
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
        events=(event,),
    )
    (decision,) = [
        row for row in result.decisions if row.capability == "workplace_injury"
    ]
    return decision


@pytest.mark.census(
    "ooss-unsic-confsal", "agenzie-marittime-i481", "contoterzismo-caiagromec"
)
@pytest.mark.parametrize(
    ("ccnl_id", "category"),
    [
        ("ooss-unsic-confsal", WorkerCategory.IMPIEGATO),
        ("agenzie-marittime-i481", WorkerCategory.IMPIEGATO),
        ("contoterzismo-caiagromec", WorkerCategory.OPERAIO),
    ],
    ids=("unsic", "maritime-agencies", "agricultural-contractors"),
)
def test_injury_day_is_paid_as_ordinary_work(
    ccnl_id: str, category: WorkerCategory
) -> None:
    """On the injury day, retain 100% of daily pay with no insurer deduction."""
    first = _MARCH.injury_on
    assert (
        _injury(ccnl_id, category, WorkInjuryEvent(first, first)).inputs["deduction"]
        == 0
    )


@pytest.mark.census("ooss-unsic-confsal")
def test_unsic_clerk_injury() -> None:
    """EUR 1863.44/26 x 3 waiting, then 71.67 less grossed-up INAIL.

    INAIL = 1863.44/170 x 40/6 x 14/12 x 60% = EUR 51.15.
    On the last day, 75% gives EUR 63.94; grossed-up, that leaves EUR 0.82.
    """
    category = WorkerCategory.IMPIEGATO
    first = _injury("ooss-unsic-confsal", category, _MARCH)
    assert first.inputs["carenza"] == Decimal("215.01")
    assert first.inputs["indemnity"] == Decimal("51.15")
    assert first.inputs["integration"] == Decimal("14.99")
    assert _injury("ooss-unsic-confsal", category, _DAY_91).inputs[
        "integration"
    ] == Decimal("0.82")


@pytest.mark.census("ooss-unsic-confsal")
def test_unsic_apprentice_injury() -> None:
    """EUR 1588.78/26 x 3 at level five; EUR 61.11 less grossed-up 43.61."""
    injury = _injury(
        "ooss-unsic-confsal", WorkerCategory.IMPIEGATO, _MARCH, contract=Apprentice(0)
    )
    assert injury.inputs["carenza"] == Decimal("183.32")
    assert injury.inputs["integration"] == Decimal("14.51")


@pytest.mark.census("agenzie-marittime-i481")
def test_agency_injury_stops_after_ten_months() -> None:
    """EUR 2137.70/26 x 3 waiting, then EUR 82.22 less full INAIL.

    INAIL = EUR 2137.70/168 x 40/6 x 14/12 x 60% = EUR 59.38; at 75%
    EUR 74.23 leaves EUR 7.99. Only the first day of July is in the cap.
    """
    ccnl_id = "agenzie-marittime-i481"
    category = WorkerCategory.IMPIEGATO
    first = _injury(ccnl_id, category, _MARCH)
    assert first.inputs["carenza"] == Decimal("246.66")
    assert first.inputs["integration"] == Decimal("22.84")
    assert _injury(ccnl_id, category, _DAY_91).inputs["integration"] == Decimal("7.99")
    for last in (date(2026, 7, 1), date(2026, 7, 2)):
        event = WorkInjuryEvent(date(2025, 9, 1), last)
        assert _injury(ccnl_id, category, event).inputs["integration"] == Decimal(
            "7.99"
        )


@pytest.mark.census("contoterzismo-caiagromec")
def test_manual_contractor_injury_stops_after_180_absence_days() -> None:
    """EUR 1793.53/26 x 3 waiting; EUR 68.98 - 49.53 = EUR 19.45.

    At day 91 insurer pay at 75% is EUR 61.91, leaving EUR 7.07.
    July's last covered day: EUR 1827.82/26 - 63.09 = EUR 7.21.
    """
    ccnl_id = "contoterzismo-caiagromec"
    category = WorkerCategory.OPERAIO
    first = _injury(ccnl_id, category, _MARCH)
    assert first.inputs["carenza"] == Decimal("206.95")
    assert first.inputs["integration"] == Decimal("19.45")
    assert _injury(ccnl_id, category, _DAY_91).inputs["integration"] == Decimal("7.07")
    for last in (date(2026, 7, 1), date(2026, 7, 2)):
        event = WorkInjuryEvent(date(2026, 1, 2), last)
        assert _injury(ccnl_id, category, event).inputs["integration"] == Decimal(
            "7.21"
        )


@pytest.mark.census("consorzi-di-bonifica-snebi")
def test_bonifica_full_salary_during_injury() -> None:
    """The insurer advance and employer share together replace the deduction."""
    injury = _injury(
        "consorzi-di-bonifica-snebi", WorkerCategory.OPERAIO, _MARCH, level="D116"
    )
    assert injury.inputs["indemnity_advanced"] == "yes"
    amounts = [
        injury.inputs[key]
        for key in ("carenza", "deduction", "indemnity", "integration")
    ]
    waiting, deduction, insurer, top_up = amounts
    assert isinstance(waiting, Decimal)
    assert isinstance(insurer, Decimal)
    assert isinstance(top_up, Decimal)
    assert waiting + insurer + top_up == deduction


@pytest.mark.census("contoterzismo-caiagromec")
def test_clerical_contractor_injury() -> None:
    """With short tenure, full pay lasts three months, followed by half pay."""
    contract = "contoterzismo-caiagromec"
    category = WorkerCategory.IMPIEGATO
    first = _injury(contract, category, _MARCH)
    assert first.inputs["carenza"] == Decimal("206.95")
    assert first.inputs["integration"] == Decimal("19.45")
    assert _injury(contract, category, _DAY_91).inputs["integration"] == Decimal(0)


@pytest.mark.census(
    "servizi-postali-appalto-fise",
    "noleggio-autobus-conducente-anav",
    "fiori-recisi-ancef",
)
@pytest.mark.parametrize(
    ("ccnl_id", "level", "waiting", "first_top_up", "last_top_up"),
    [
        ("servizi-postali-appalto-fise", "2", "191.66", "19.08", "7.88"),
        ("noleggio-autobus-conducente-anav", "C2", "195.53", "19.46", "8.04"),
        ("fiori-recisi-ancef", "4", "114.59", "18.22", "6.86"),
    ],
    ids=("postal-clerk", "coach-hire", "flowers"),
)
def test_ordinary_injury_to_recovery(
    ccnl_id: str, level: str, waiting: str, first_top_up: str, last_top_up: str
) -> None:
    """Use monthly pay over 26, with all of INAIL set off from the target.

    Postal 1661.07 and coach 1694.56 pay three waiting days in full;
    flowers 1655.26 pays three at 60%. First top-ups are 63.89 - 44.81,
    65.17 - 45.71 and 63.66 - 45.44. The last day (91 days after injury)
    deducts 56.01, 57.14 and 56.80 respectively instead.
    """
    category = WorkerCategory.IMPIEGATO
    day = _MARCH.injury_on
    first = _injury(ccnl_id, category, WorkInjuryEvent(day, day), level=level)
    assert first.inputs["deduction"] == 0
    initial = _injury(ccnl_id, category, _MARCH, level=level)
    assert initial.inputs["carenza"] == Decimal(waiting)
    assert initial.inputs["integration"] == Decimal(first_top_up)
    assert _injury(ccnl_id, category, _DAY_91, level=level).inputs[
        "integration"
    ] == Decimal(last_top_up)


@pytest.mark.census("servizi-postali-appalto-fise")
def test_postal_manual_worker_excludes_edr_from_target() -> None:
    """EUR 1650.74/26 x 3 waiting, then EUR 63.49 less the full insurer pay.

    EDR 10.33 still counts for the absence deduction and insurer base.
    The first insurer day pays 44.81; day 91 pays 56.01 instead.
    """
    agreement = "servizi-postali-appalto-fise"
    category = WorkerCategory.OPERAIO
    day = _MARCH.injury_on
    first = _injury(agreement, category, WorkInjuryEvent(day, day), level="2")
    assert first.inputs["deduction"] == 0
    initial = _injury(agreement, category, _MARCH, level="2")
    assert initial.inputs["carenza"] == Decimal("190.47")
    assert initial.inputs["integration"] == Decimal("18.68")
    assert _injury(agreement, category, _DAY_91, level="2").inputs[
        "integration"
    ] == Decimal("7.48")


@pytest.mark.census("fiori-recisi-ancef")
def test_flower_apprentice_injury_bands() -> None:
    """EUR 1478.65/26 x 3 x 60%; of 56.87 take 80% then 90%, less 40.59."""
    ccnl_id = "fiori-recisi-ancef"
    category = WorkerCategory.IMPIEGATO
    apprentice = Apprentice(0)
    first = _injury(ccnl_id, category, _MARCH, contract=apprentice)
    assert first.inputs["carenza"] == Decimal("102.37")
    assert first.inputs["integration"] == Decimal("4.91")
    assert first.inputs["indemnity"] == Decimal("40.59")
    assert first.inputs["indemnity_advanced"] == "yes"
    for first_date, expected in (
        (date(2026, 3, 13), "4.91"),
        (date(2026, 3, 12), "10.59"),
    ):
        event = WorkInjuryEvent(first_date, date(2026, 4, 1))
        assert _injury(ccnl_id, category, event, contract=apprentice).inputs[
            "integration"
        ] == Decimal(expected)
