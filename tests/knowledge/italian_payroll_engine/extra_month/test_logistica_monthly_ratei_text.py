"""The 13th and 14th paid by the month in the craft firms of Logistica, art. 8.

Testo unico of 6 December 2024, signed 25 September 2025, craft section, p. 111:
"le aziende artigiane, previo consenso reso per iscritto del lavoratore
interessato, potranno erogare mensilmente i ratei relativi alle predette
mensilità supplementari"; the consent can be revoked at any time.

A month pays a twelfth of each component of the two extra months.  In June 2026:

- staff, level 3: 1,916.84 / 12 = 159.74 and EPA 30.00 / 12 = 2.50, 162.24 of
  the 14th; the 13th has the EDR of 9.70 / 12 = 0.81 too, 163.05;
- driver C3: 1,971.61 / 12 = 164.30 and 50.00 / 12 = 4.17, 168.47; the EDR of
  10.04 / 12 = 0.84, 169.31.

With the consent in force from January to April and in June, the July payment of
the 14th has the seven months left: staff 1,916.84 * 7 / 12 = 1,118.16 and
17.50, 1,135.66; driver 1,150.11 and 29.17, 1,179.28.  With the consent in every
month but May the 13th of December pays May alone, one twelfth.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import MonthlyRateiEvent
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.extra_month.builders_logistica import (
    DRIVERS,
    STAFF,
    calculate,
    employer,
    employment,
    ratei,
)

_CRAFT = "artigianato"


def _consent(month: int) -> MonthlyRateiEvent:
    return MonthlyRateiEvent(date(2026, month, 1))


def _chain(ccnl: str) -> dict[str, dict[str, Decimal] | Decimal]:
    """Return what the runs of 2026 pay, with the consent out of force in May.

    Returns:
        The ratei of each regular run and the gross of the two extra months.
    """
    worker = employment(ccnl)
    state = fresh_tax_year(2026)
    paid: dict[str, dict[str, Decimal] | Decimal] = {}
    for month in range(1, 13):
        run = PayrollRun.regular(2026, month)
        events = () if month == 5 else (_consent(month),)
        result = calculate(worker, _CRAFT, run, *events, state=state)
        paid[str(month)] = ratei(result)
        state = result.closing_state
        extra = {6: PayrollRun.fourteenth, 12: PayrollRun.thirteenth}.get(month)
        if extra is not None:
            result = calculate(worker, _CRAFT, extra(2026, month), state=state)
            paid[f"extra-{month}"] = result.period_gross
            state = result.closing_state
    return paid


def _check(ccnl: str, thirteenth: str, fourteenth: str, july: str) -> None:
    paid = _chain(ccnl)
    month = {"thirteenth": Decimal(thirteenth), "fourteenth": Decimal(fourteenth)}

    assert [paid[str(m)] for m in range(1, 13)] == [
        {} if m == 5 else month for m in range(1, 13)
    ]
    assert paid["extra-6"] == Decimal(july)
    assert paid["extra-12"] == Decimal(thirteenth)


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_months_of_the_staff() -> None:
    """Level 3: 163.05 and 162.24 a month, 1,135.66 in July, 163.05 in December."""
    _check(STAFF, "163.05", "162.24", "1135.66")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_months_of_the_driver() -> None:
    """Level C3: 169.31 and 168.47 a month, 1,179.28 in July, 169.31 in December."""
    _check(DRIVERS, "169.31", "168.47", "1179.28")


def test_the_end_pays_the_months_left() -> None:
    """The end on 31 March pays March of the 13th and seven months of the 14th.

    January and February were paid with their months: of the three months of the
    13th one is left, 163.05; of the nine of the 14th (from July 2025) seven,
    1,135.66.
    """
    worker = employment(STAFF, ended=date(2026, 3, 31))
    state = fresh_tax_year(2026)
    for month in (1, 2):
        run = PayrollRun.regular(2026, month)
        state = calculate(
            worker, _CRAFT, run, _consent(month), state=state
        ).closing_state

    result = calculate(
        worker, _CRAFT, PayrollRun.regular(2026, 3), _consent(3), state=state
    )

    assert ratei(result) == {
        "thirteenth": Decimal("163.05"),
        "fourteenth": Decimal("1135.66"),
    }


def test_the_year_plan_pays_the_same_ratei() -> None:
    """The plan of the year: the months, July and December as the single runs."""
    plan = CompetenceYearPlan(
        year=2026,
        employment=employment(STAFF),
        employer=employer(_CRAFT),
        opening_state=fresh_tax_year(2026),
        periods={m: PeriodFacts(events=(_consent(m),)) for m in range(1, 13) if m != 5},
    )
    runs = {
        str(r.run.run_id): r
        for r in PayrollEngine.bundled().calculate_competence_year(plan).period_results
        if r.run is not None
    }

    assert ratei(runs["2026-04-regular"]) == {
        "thirteenth": Decimal("163.05"),
        "fourteenth": Decimal("162.24"),
    }
    assert ratei(runs["2026-05-regular"]) == {}
    assert runs["2026-06-fourteenth"].period_gross == Decimal("1135.66")
    assert runs["2026-12-thirteenth"].period_gross == Decimal("163.05")


@pytest.mark.parametrize("subsector", ["cooperazione_soci", None])
def test_only_a_craft_firm_may_pay_them_so(subsector: str | None) -> None:
    """The clause is of the craft section alone."""
    with pytest.raises(MissingRuleError, match="extra months by the month"):
        calculate(
            employment(STAFF), subsector, PayrollRun.regular(2026, 6), _consent(6)
        )
