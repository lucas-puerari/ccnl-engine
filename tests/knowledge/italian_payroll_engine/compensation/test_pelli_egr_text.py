"""Pelli Assopellettieri art. 10, Elemento di Garanzia Retributiva (p. 15).

"a favore dei lavoratori dipendenti da aziende prive della contrattazione
aziendale o territoriale e che non percepiscono altri trattamenti economici
individuali o collettivi [...] L'importo dell'EGR, pari a 230,00 euro lordi
[...] sarà erogato con la retribuzione del mese di febbraio di ogni anno con
riferimento all'anno precedente. L'importo dell'EGR sarà elevato a 310,00
euro lordi annui con decorrenza dall'anno 2024 [...] proporzionalmente
ridotto in dodicesimi per gli altri lavoratori, considerando come mese
intero la frazione di mese superiore a 15 giorni. Sarà altresì
riproporzionato per i lavoratori a tempo parziale".

Level 4 operaio, firm without second-level bargaining, February 2026:

- in service all of 2025: 310.00;
- hired on 10 July 2025, six months of 2025 (July counts, 22 days): 155.00;
- part time 20 of 40 hours: 155.00;
- a superminimo closes it; nothing in March.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("pelli-cuoio-industria-assopellettieri")


def _egr(
    *,
    month: int = 2,
    hired: date = date(2020, 1, 1),
    hours: int | None = None,
    individual: tuple[IndividualElement, ...] = (),
) -> list[Decimal]:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                headcount=Headcount(50), second_level_premium=False
            ),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id="pelli-cuoio-industria-assopellettieri",
            level_code="4",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(hired, None),
            individual_elements=individual,
            weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
            full_time_weekly_hours=None if hours is None else WeeklyHours(Decimal(40)),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]


@pytest.mark.parametrize(
    ("hired", "hours", "amount"),
    [
        (date(2020, 1, 1), None, "310.00"),
        (date(2025, 7, 10), None, "155.00"),
        (date(2020, 1, 1), 20, "155.00"),
    ],
    ids=["whole-year", "six-months", "part-time"],
)
def test_the_egr_is_paid_in_february_in_twelfths(
    hired: date, hours: int | None, amount: str
) -> None:
    """310 for the year before, in twelfths and in proportion to the hours."""
    assert _egr(hired=hired, hours=hours) == [Decimal(amount)]


def test_a_superminimo_closes_the_egr() -> None:
    """'Che non percepiscono altri trattamenti economici individuali'."""
    superminimo = IndividualElement("superminimo", Decimal(50))
    assert _egr(individual=(superminimo,)) == []


def test_no_egr_outside_february() -> None:
    """'Con la retribuzione del mese di febbraio'."""
    assert _egr(month=3) == []
