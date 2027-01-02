"""Private pharmacies, the pay of every level: arts. 3, 53-59, Tabelle A-D.

CCNL of 7 September 2021, PDF pp. 8, 23-24 and 57-60.  The column TOTALE of Tabelle A
(urban) and B (subsidised rural) is paga base, contingenza, EDR 10.33 and, for the
quadri, the ISQ of Tabella C: 130.00 for Q1, 100.00 for Q2 and Q3.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import BonusEvent, OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    HigherDuties,
    IndividualElement,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.builders_pharmacy import (
    BOTH,
    RURAL,
    URBAN,
    both,
    pharmacist,
    pharmacy_run,
    total,
)

_EACH = pytest.mark.parametrize(
    "ccnl", [pytest.param(URBAN, marks=BOTH[0]), pytest.param(RURAL, marks=BOTH[1])]
)
_TOTALS = {
    "Q1": ("2345.37", "2278.61"),
    "Q2": ("2139.97", "2080.00"),
    "Q3": ("2069.97", "2012.80"),
    "1": ("1969.97", "1912.80"),
    "2": ("1747.88", "1699.24"),
    "3": ("1659.50", "1614.30"),
    "4": ("1542.75", "1502.06"),
    "5": ("1421.37", "1385.41"),
    "6": ("1327.25", "1294.93"),
}
#: Tabella D, "Scatti di anzianità (1.2.1996)", p. 60.
_STEPS = {
    "Q1": "25.82",
    "Q2": "25.30",
    "Q3": "25.30",
    "1": "25.30",
    "2": "23.24",
    "3": "22.72",
    "4": "20.65",
    "5": "20.14",
    "6": "19.62",
}


@pytest.mark.parametrize(
    ("ccnl", "level", "gross"),
    [
        pytest.param(ccnl, level, totals[n], marks=BOTH[n], id=f"{name}-{level}")
        for n, (ccnl, name) in enumerate(((URBAN, "urban"), (RURAL, "rural")))
        for level, totals in _TOTALS.items()
    ],
)
def test_the_month_is_the_total_of_the_table(ccnl: str, level: str, gross: str) -> None:
    """The printed TOTALE of each level, pp. 57 and 58."""
    result = pharmacy_run(pharmacist(ccnl, level), 3)

    assert result.period_gross == Decimal(gross)


@_EACH
@pytest.mark.parametrize(("level", "step"), _STEPS.items(), ids=list(_STEPS))
def test_fifteen_increments_at_most(ccnl: str, level: str, step: str) -> None:
    """Art. 53: "15 scatti biennali"; 32 years of service give no sixteenth."""
    worker = pharmacist(ccnl, level, date(1996, 2, 1))
    older = replace(
        worker,
        seniority=SeniorityFact.since(
            date(1994, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
    )

    assert total(pharmacy_run(worker, 3), "seniority") == 15 * Decimal(step)
    assert total(pharmacy_run(older, 3), "seniority") == 15 * Decimal(step)


@both("1792.75", "1752.06")
def test_the_increments_of_before_1996_keep_their_amount(
    ccnl: str, amount: Decimal
) -> None:
    """Art. 53 (p. 24): "escluso il ricalcolo in base alla allegata Tabella D".

    The worker states the award as matured: 250.00 in place of 15 x 20.65 = 309.75.
    """
    worker = replace(
        pharmacist(ccnl, hired=date(1990, 1, 1)),
        seniority=SeniorityFact(
            months=434,
            as_of=date(2026, 3, 1),
            source=SenioritySource.EMPLOYER_RECORDS,
            earned=EarnedIncrements(15, Decimal(250)),
        ),
    )

    assert pharmacy_run(worker, 3).period_gross == amount


@both("11.28", "11.00")
def test_a_merit_pay_is_in_the_hour_and_not_in_the_premium(
    ccnl: str, amount: Decimal
) -> None:
    """Arts. 54 and 55, a superminimo of 100.00 and an hour of overtime.

    1,642.75 / 173 + 1,542.75 / 173 x 20% = 9.50 + 1.78; the merit pay is added to
    the month whole (art. 59).
    """
    worker = replace(
        pharmacist(ccnl),
        individual_elements=(
            IndividualElement(code="superminimo", monthly=Decimal(100)),
        ),
    )
    hour = OvertimeEvent(date(2026, 3, 10), Decimal(1), kind=OvertimeKind.WEEKDAY)
    result = pharmacy_run(worker, 3, hour)

    assert total(result, "allowance_superminimo") == 100
    assert total(result, "_evt0") == amount


@both("375.40", "365.81")
def test_a_pharmacist_stands_in_for_the_director(ccnl: str, amount: Decimal) -> None:
    """Art. 3 (p. 8): "pari alla differenza retributiva tra l'Area Q1 ed il primo".

    2,345.37 - 1,969.97 in an urban pharmacy, 2,278.61 - 1,912.80 in a rural one.
    """
    duty = HigherDuties("Q1", date(2026, 3, 1), date(2026, 3, 31), replaces_absent=True)
    worker = replace(pharmacist(ccnl, "1"), higher_duties=(duty,))

    assert total(pharmacy_run(worker, 3), "allowance_HIGHER_DUTIES") == amount


@_EACH
@pytest.mark.parametrize("level", ["Q3", "1", "6"])
def test_a_pharmacy_has_no_operai(ccnl: str, level: str) -> None:
    """Art. 58 (p. 24): six levels "degli impiegati", three areas "dei Quadri"."""
    worker = replace(pharmacist(ccnl, level), category=WorkerCategory.OPERAIO)

    with pytest.raises(InvalidInputError):
        pharmacy_run(worker, 3)


@pytest.mark.census(URBAN)
def test_fifty_covid_vaccinations_are_paid_two_euro_each() -> None:
    """Allegato III (p. 45): "non inferiore a 2,00 euro lordi"; 50 x 2.00."""
    bonus = BonusEvent(date(2026, 3, 10), 50 * Decimal(2))
    result = pharmacy_run(pharmacist(URBAN), 3, bonus)

    assert result.period_gross == Decimal("1642.75")
