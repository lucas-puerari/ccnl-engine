"""The bundled edilizia-industria tables, priced by hand from their sources.

Operaio of level 2 working 168 ordinary hours and 21 days in March 2026:
the elements of the table of the work province against the amounts the
Cassa Edile documents print (Milano: paghe dal 1 marzo 2026 p. 1 and
contributi dal 1 gennaio 2026; Alessandria: tabelle operai and contributi
dal 1 marzo 2026), the national minimo and contingenza read from the run.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from ccnl_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from ccnl_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    PeriodState,
    Permanent,
    WorkerCategory,
)
from tests.integration.ccnl_engine.irpef.declaration.builders import RENEWAL_WAIVED
from tests.knowledge.ccnl_engine.seniority.builders import new_hire
from tests.knowledge.ccnl_engine.severance.builders import no_tfr_fund
from tests.knowledge.ccnl_engine.support import EMPLOYER

_ENGINE = PayrollEngine.bundled()
_HOURS = Decimal(168)
_DAYS = 21
_RUN = "2026-03-regular"


def _cent(amount: Decimal) -> Decimal:
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _run(
    province: str,
    ccnl_id: str = "edilizia-ance",
    category: WorkerCategory = WorkerCategory.OPERAIO,
) -> PeriodResult:
    hours = ContributableHours(_HOURS) if category is WorkerCategory.OPERAIO else None
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="2",
                category=category,
                seniority=new_hire(2026),
                roles=frozenset(),
                tfr_fund=no_tfr_fund(2026),
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(
                ordinary_hours_worked=hours,
                presence_days=_DAYS,
                work_province=province,
            ),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )


def _amounts(result: PeriodResult) -> dict[str, Decimal]:
    return {
        item.item_id.removesuffix(f"_{_RUN}"): item.amount for item in result.pay_items
    }


def _amounts_of_funds(result: PeriodResult) -> dict[str, Decimal]:
    return {
        item.item_id.replace(f"_{_RUN}", ""): item.amount
        for item in result.pay_items
        if item.item_id.endswith(("_er", "_emp"))
    }


def _territorial_codes(result: PeriodResult) -> list[str]:
    return [i.code for i in result.issues if i.capability == "territorial_supplement"]


def test_milano_operaio_is_paid_the_table_of_march_2026() -> None:
    """ITS 1.35 and EVR 0.29 an hour, mensa 10.00 and trasporto 4.82 a day."""
    result = _run("IT-MI")
    amounts = _amounts(result)
    assert (
        amounts["allowance_its"] == _cent(Decimal("1.35") * _HOURS) == Decimal("226.80")
    )
    assert amounts["allowance_evr"] == Decimal("48.72")
    assert amounts["allowance_mensa"] == Decimal("10.00") * _DAYS
    assert amounts["allowance_trasporto"] == Decimal("101.22")
    assert _territorial_codes(result) == []


def test_milano_its_is_in_the_percentages_and_the_cassa_base_the_evr_is_not() -> None:
    """4.95%, 18.5% and the Cassa 1.875% + 0.375% on minimo, contingenza and ITS."""
    amounts = _amounts(_run("IT-MI"))
    base = (
        amounts["base_salary"]
        + amounts["allowance_CONTINGENZA"]
        + amounts["allowance_its"]
    )
    assert amounts["riposi_annui"] == _cent(base * Decimal("0.0495"))
    assert amounts["cassa_edile"] == _cent(base * Decimal("0.185"))
    funds = _amounts_of_funds(_run("IT-MI"))
    assert funds["cassa_edile_contributi_er"] == _cent(base * Decimal("0.01875"))
    assert funds["cassa_edile_contributi_emp"] == _cent(base * Decimal("0.00375"))
    assert funds["istruzione_professionale_er"] == _cent(base * Decimal("0.01"))
    assert funds["fondo_prepensionamenti_er"] == _cent(base * Decimal("0.002"))


def test_alessandria_puts_the_mensa_and_the_edr_in_the_totale_1() -> None:
    """Mensa 0.45 an hour in the 4.95%; the Cassa 1.87% + 0.38% on the Totale 1."""
    result = _run("IT-AL")
    amounts = _amounts(result)
    assert amounts["allowance_mensa"] == _cent(Decimal("0.45") * _HOURS)
    percentages = (
        amounts["base_salary"]
        + amounts["allowance_CONTINGENZA"]
        + amounts["allowance_its"]
        + amounts["allowance_mensa"]
    )
    assert amounts["riposi_annui"] == _cent(percentages * Decimal("0.0495"))
    totale_1 = percentages + amounts["allowance_EDR"]
    funds = _amounts_of_funds(result)
    assert funds["cassa_edile_contributi_er"] == _cent(totale_1 * Decimal("0.0187"))
    assert funds["cassa_edile_contributi_emp"] == _cent(totale_1 * Decimal("0.0038"))
    assert funds["ape_er"] == _cent(totale_1 * Decimal("0.028"))
    assert _territorial_codes(result) == ["territorial_value_missing"]


def test_milano_impiegato_is_paid_premio_evr_and_monthly_allowances() -> None:
    """Level 2: premio 215.94, EVR 49.95, mensa 160.78, trasporto 90.56."""
    result = _run("IT-MI", "edilizia-ance-impiegati", WorkerCategory.IMPIEGATO)
    amounts = _amounts(result)
    assert amounts["allowance_premio_produzione"] == Decimal("215.94")
    assert amounts["allowance_evr"] == Decimal("49.95")
    assert amounts["allowance_mensa"] == Decimal("160.78")
    assert amounts["allowance_trasporto"] == Decimal("90.56")
    assert "cassa_edile_contributi_er" not in _amounts_of_funds(result)
    assert _territorial_codes(result) == []


def test_roma_names_the_its_it_has_no_amount_for() -> None:
    """The ITS of Roma is a missing gap: unpriced and named, never a zero."""
    result = _run("IT-RM")
    assert "allowance_its" not in _amounts(result)
    (issue,) = (i for i in result.issues if i.capability == "territorial_supplement")
    assert issue.code == "territorial_value_missing"
    assert "its" in issue.message
    assert not result.is_payable
