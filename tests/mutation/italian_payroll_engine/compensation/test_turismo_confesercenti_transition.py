"""Turismo Confesercenti: the increment in progress on 31 December 2017.

Renewal of 18 July 2018, CNEL 90033, PDF p. 64 (sha256
58c26b5cf30bd09349b5b53e10e7fe8eeffea2310f52ed782aa1632d5f5c5f3c): "Dal 1°
gennaio 2018, gli scatti di anzianità vengono riconosciuti con cadenza
quadriennale" and "con riferimento al solo scatto di anzianità in corso di
maturazione alla data del 31 dicembre 2017, resta valida la disciplina [...]
come previsto dal CCNL Turismo 4 marzo 2010" (36 months), restated by CNEL
246905 arts. 320, 364 and 385 c. 2.  Level 4 33.05 EUR an increment
(art. 164).  The alberghi (art. 164) and the agenzie (art. 407) keep 36.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

_SINCE_2012 = SeniorityFact.since(date(2012, 3, 1), SenioritySource.PAYSLIP)


def _seniority(subsector: str | None, fact: SeniorityFact, month: int) -> Decimal:
    """Return the level 4 increments of ``month`` 2026.

    Returns:
        The sum of the seniority pay items.
    """
    result = regular_period(
        month=month,
        employment=Employment(
            ccnl_id="turismo-confesercenti",
            level_code="4",
            seniority=fact,
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(5), subsector=subsector),
    )
    return sum(
        (i.amount for i in result.pay_items if i.kind == "seniority_earning"),
        Decimal(0),
    )


@pytest.mark.parametrize(
    "subsector", ["pubblici_esercizi", "aziende_minori", "ristorazione_collettiva"]
)
@pytest.mark.parametrize(("month", "amount"), [(2, "99.15"), (3, "132.20")])
def test_a_pubblici_esercizi_worker_of_2012_matures_the_fourth_in_march_2026(
    subsector: str, month: int, amount: str
) -> None:
    """1 March 2015 and 2018 at 36 months, 2022 and 2026 at 48."""
    assert _seniority(subsector, _SINCE_2012, month) == Decimal(amount)


@pytest.mark.parametrize("subsector", [None, "agenzie_viaggio"])
@pytest.mark.parametrize("month", [2, 3])
def test_the_alberghi_and_agenzie_keep_36_months(
    subsector: str | None, month: int
) -> None:
    """167 and 168 months both give four increments every 36 months."""
    assert _seniority(subsector, _SINCE_2012, month) == Decimal("132.20")


@pytest.mark.parametrize(
    ("start", "month", "amount"),
    [
        (date(2015, 1, 1), 1, "99.15"),
        (date(2015, 1, 1), 2, "99.15"),
        (date(2018, 1, 1), 1, "66.10"),
        (date(2017, 1, 1), 1, "66.10"),
    ],
    ids=["matured-on-the-change", "next-month", "started-2018", "started-2017"],
)
def test_the_start_decides_the_in_progress_increment(
    start: date, month: int, amount: str
) -> None:
    """1/1/2015: 2018, 2022, 2026; 1/1/2018: 2022, 2026; 1/1/2017: 2020, 2024."""
    fact = SeniorityFact.since(start, SenioritySource.EMPLOYER_RECORDS)
    assert _seniority("pubblici_esercizi", fact, month) == Decimal(amount)


@pytest.mark.parametrize(("month", "amount"), [(2, "99.15"), (3, "132.20")])
def test_a_partial_history_reads_back_the_start(month: int, amount: str) -> None:
    """159 months on 1 June 2025 is the service of 1 March 2012."""
    fact = SeniorityFact(159, date(2025, 6, 1), SenioritySource.PAYSLIP)
    assert _seniority("pubblici_esercizi", fact, month) == Decimal(amount)


@pytest.mark.parametrize(("month", "amount"), [(2, "99.15"), (3, "132.20")])
def test_earned_increments_do_not_move_the_schedule(month: int, amount: str) -> None:
    """A stated count of earned increments prices them; the start dates them."""
    fact = SeniorityFact(
        159,
        date(2025, 6, 1),
        SenioritySource.PAYSLIP,
        earned=EarnedIncrements(3, Decimal("99.15")),
    )
    assert _seniority("pubblici_esercizi", fact, month) == Decimal(amount)
