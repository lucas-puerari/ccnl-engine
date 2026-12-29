"""The monthly pay a day of absence divides, where its clause names it.

Materiali da costruzione art. 24 ("elementi mensilizzati della retribuzione"),
Alimentari art. 51 A b) ("la retribuzione mensile"), Edilizia artigianato
art. 48 (n. 6, the increments), ANAV art. 46 c. 3 ("gli elementi mensili della
retribuzione"), Ortofrutticoli art. 70 (paga base and increments) and Operai
agricoli art. 54 (increments "frazionabili ad ora e/o a giornata").  The
overtime premiums of the same CCNLs count other elements.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


def _run(ccnl_id: str, level: str, *roles: str) -> PeriodResult:
    """Return March 2026 with the 16th off, for a worker hired on 1 January 2014.

    Returns:
        The result of the run.
    """
    return regular_period(
        year=2026,
        month=3,
        employment=Employment(
            ccnl_id=ccnl_id,
            level_code=level,
            seniority=SeniorityFact.since(
                date(2014, 1, 1), SenioritySource.EMPLOYER_RECORDS
            ),
            roles=frozenset(roles),
            tfr_fund=no_tfr_fund(2026),
            tfr_treasury_fund=False,
            contract_type=Permanent(),
            pension_fund=NoPensionFund(),
        ),
        events=(AbsenceEvent(date(2026, 3, 16), Decimal(8), working_days=1),),
    )


def _day_off(ccnl_id: str, level: str, *roles: str) -> tuple[Decimal, set[str]]:
    """Return what the day off deducts.

    Returns:
        The amount, and the elements divided.
    """
    result = _run(ccnl_id, level, *roles)
    decision = next(d for d in result.decisions if d.capability == "absence")
    assert str(decision.inputs["hourly_base_rule"]).endswith(".base_excluded")
    divided = {k[12:-1] for k in decision.inputs if k.startswith("hourly_base[")}
    return result.unpaid_absence_deduction, divided


@pytest.mark.census("materiali-costruzione-lapidei-confapi")
def test_materiali_divide_every_monthly_element() -> None:
    """(2014.85 + 44.95 + EDR 10.33) x 8 / 174 = 95.18; 94.70 without the EDR."""
    amount, divided = _day_off("materiali-costruzione-lapidei-confapi", "5")

    assert amount == Decimal("95.18")
    assert divided == {"base_salary", "seniority", "EDR"}


@pytest.mark.census("alimentari-federalimentare")
def test_alimentari_divide_the_monthly_pay() -> None:
    """(1566.16 + 145.30 + 522.32 + 10.33) x 8 / 173 = 103.77; the IAR is out.

    A quadro 1S: (2770.85 + 257.10 + 545.72 + 10.33 + 100) x 8 / 173 = 170.36.
    """
    amount, divided = _day_off("alimentari-federalimentare", "3")
    assert amount == Decimal("103.77")
    assert divided == {"base_salary", "seniority", "CONTINGENZA", "EDR"}

    amount, divided = _day_off("alimentari-federalimentare", "1S", "quadro")
    assert amount == Decimal("170.36")
    assert "IND_FUNZIONE_QUADRO" in divided


@pytest.mark.census("edilizia-artigianato-cna")
def test_building_crafts_divide_the_increments_too() -> None:
    """(1646.04 + 62.75 + 522.91) x 8 / 173 = 103.20; the EDR is not listed."""
    amount, divided = _day_off("edilizia-artigianato-cna", "5")

    assert amount == Decimal("103.20")
    assert divided == {"base_salary", "seniority", "CONTINGENZA"}


@pytest.mark.census("noleggio-autobus-conducente-anav")
def test_bus_hire_divides_the_monthly_elements() -> None:
    """(1126.97 + 163.02 + 517.26 + 10.33 + 40) / 26 = 71.45 at C2.

    The allowance of a quadro, 51 a month, is useful to the TFR and the extra
    months alone.
    """
    amount, divided = _day_off("noleggio-autobus-conducente-anav", "C2")
    assert amount == Decimal("71.45")
    assert {"EDR", "EDR_RINNOVO"} <= divided

    _, divided = _day_off("noleggio-autobus-conducente-anav", "Q2", "quadro")
    assert "INDENNITA_FUNZIONE" not in divided


@pytest.mark.census("ortofrutticoli-agrumari")
def test_fruit_and_vegetables_divide_pay_and_increments() -> None:
    """(1908.07 + 109.20) / 26 = 77.59; the allowance of the quadri is out."""
    amount, divided = _day_off("ortofrutticoli-agrumari", "3")
    assert amount == Decimal("77.59")
    assert divided == {"base_salary", "seniority"}

    _, divided = _day_off("ortofrutticoli-agrumari", "Q", "quadro")
    assert "IND_FUN" not in divided


@pytest.mark.census("operai-agricoli-florovivaisti")
def test_farm_workers_divide_the_increments_too() -> None:
    """(1458.61 + 5 x 12.50) / 26 = 58.50 in the first area."""
    amount, divided = _day_off("operai-agricoli-florovivaisti", "Area1")

    assert amount == Decimal("58.50")
    assert divided == {"base_salary", "seniority"}


@pytest.mark.census("edilizia-ance-impiegati")
def test_building_clerks_keep_the_pay_of_the_overtime_hour() -> None:
    """Art. 44 does not say which elements an absence divides: our reading.

    (1676.02 + 52.30 + 523.35 + 10.33) x 8 / 173 = 104.60 at level 5: the
    allowance of the directors, 25% of 2199.37, stays whole.  With it the day
    would deduct 549.84 x 8 / 173 = 25.43 more.
    """
    ccnl = load_ccnl("edilizia-ance-impiegati")
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.absence_rules is not None
    assert ccnl.work_rules.absence_rules.base_excluded is None

    result = _run("edilizia-ance-impiegati", "5", "direttivo_senza_limitazione_orario")
    assert result.period_gross == Decimal("2811.84")
    assert result.unpaid_absence_deduction == Decimal("104.60")


@pytest.mark.parametrize(
    "ccnl_id",
    [
        "materiali-costruzione-lapidei-confapi",
        "alimentari-federalimentare",
        "edilizia-artigianato-cna",
        "noleggio-autobus-conducente-anav",
        "ortofrutticoli-agrumari",
        "operai-agricoli-florovivaisti",
    ],
)
def test_an_element_left_out_is_one_of_the_file(ccnl_id: str) -> None:
    """A code no level pays would leave nothing out."""
    ccnl = load_ccnl(ccnl_id)
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.absence_rules is not None
    excluded = ccnl.work_rules.absence_rules.base_excluded

    assert excluded is not None
    assert set(excluded) <= {
        a.code for level in ccnl.levels for a in level.fixed_allowances
    }
