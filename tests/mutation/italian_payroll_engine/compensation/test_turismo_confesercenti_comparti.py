"""Turismo Confesercenti: seniority and overtime of each comparto.

CNEL 246905 (sha256 38061d11d7b5e582597082787cde42e0f7d4d0878a80a68cb140cea033cbd180):
six increments at the same amounts by level, level 4 33.05 EUR (art. 164,
p. 120).  The stabilimenti balneari (art. 364, p. 237), paid with the
pubblici esercizi, and the ristorazione collettiva (art. 320, p. 213)
mature them every four years from 2018; the agenzie di viaggio every three
(art. 407, p. 263), eight for the staff in service on 30 April 1990 (art.
408).  Art. 394 (pp. 257-258): the agenzie pay festivo overtime 40% and
night overtime 50%, art. 395 the ordinary festivo 40%; the other comparti
30% and 60%, plus the 20% of the ordinary festivo on a holiday.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.working_time.models import WorkKind
from italian_payroll_engine.working_time.subsector.rules import with_subsector
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("turismo-confesercenti")


_CCNL = load_ccnl("turismo-confesercenti")


def _seniority(subsector: str | None, months: int, hired: date) -> Decimal:
    """Return the level 4 increments of June 2026 after ``months`` of service.

    Returns:
        The sum of the seniority pay items.
    """
    result = regular_period(
        month=6,
        employment=Employment(
            ccnl_id="turismo-confesercenti",
            level_code="4",
            seniority=SeniorityFact(months, date(2026, 6, 1), SenioritySource.PAYSLIP),
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired),
        ),
        employer=EmployerProfile(headcount=Headcount(5), subsector=subsector),
    )
    return sum(
        (i.amount for i in result.pay_items if i.kind == "seniority_earning"),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("subsector", "months", "amount"),
    [
        ("pubblici_esercizi", 47, "0"),
        ("pubblici_esercizi", 48, "33.05"),
        ("ristorazione_collettiva", 47, "0"),
        ("ristorazione_collettiva", 48, "33.05"),
        ("agenzie_viaggio", 35, "0"),
        ("agenzie_viaggio", 36, "33.05"),
        ("agenzie_viaggio", 72, "66.10"),
        (None, 36, "33.05"),
    ],
    ids=[
        "balneari-47",
        "balneari-48",
        "ristorazione-47",
        "ristorazione-48",
        "agenzie-35",
        "agenzie-36",
        "agenzie-72",
        "alberghi-36",
    ],
)
def test_each_comparto_matures_on_its_cadence(
    subsector: str | None, months: int, amount: str
) -> None:
    """Balneari and ristorazione every 48 months, agenzie every 36."""
    assert _seniority(subsector, months, date(2018, 1, 1)) == Decimal(amount)


@pytest.mark.parametrize(
    ("hired", "amount"),
    [(date(1990, 4, 30), "264.40"), (date(1990, 5, 1), "198.30")],
    ids=["in-service-1990", "hired-after"],
)
def test_the_agenzie_staff_of_1990_keep_eight(hired: date, amount: str) -> None:
    """Art. 408: eight increments (8 x 33.05) for the staff of 30 April 1990."""
    assert _seniority("agenzie_viaggio", 420, hired) == Decimal(amount)


def _rates(subsector: str | None) -> dict[str, Decimal]:
    ccnl, unknown = with_subsector(_CCNL, subsector, None, level_code="4")
    assert not unknown
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    found: dict[str, Decimal] = {}
    for band in supplements.overtime_bands:
        value = band.rate.periods[-1].value
        assert value is not None
        for kind in band.applies_to_kinds:
            assert kind not in found, band.code
            found[kind] = value
    for supplement in supplements.supplement_bands:
        if supplement.work == "holiday":
            value = supplement.rate.periods[-1].value
            assert value is not None
            found["ordinary_holiday"] = value
    return found


@pytest.mark.parametrize(
    ("subsector", "holiday", "night", "both", "rest", "ordinary"),
    [
        (None, "0.50", "0.60", "0.80", "0.30", "0.20"),
        ("pubblici_esercizi", "0.50", "0.60", "0.80", "0.30", "0.20"),
        ("agenzie_viaggio", "0.40", "0.50", "0.50", "0.40", "0.40"),
    ],
)
def test_the_agenzie_bands_replace_the_general_ones(
    subsector: str | None,
    holiday: str,
    night: str,
    both: str,
    rest: str,
    ordinary: str,
) -> None:
    """One rate a kind: the agenzie bands take the place of the general ones."""
    assert _rates(subsector) == {
        WorkKind.WEEKDAY: Decimal("0.30"),
        WorkKind.HOLIDAY: Decimal(holiday),
        WorkKind.NIGHT: Decimal(night),
        WorkKind.NIGHT_HOLIDAY: Decimal(both),
        WorkKind.REST_DAY: Decimal(rest),
        "ordinary_holiday": Decimal(ordinary),
    }
