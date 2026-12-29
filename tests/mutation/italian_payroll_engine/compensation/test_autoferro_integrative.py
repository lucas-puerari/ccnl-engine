"""Hand oracle: the trattamento integrativo of the Autoferrotranvieri.

Intesa 11 dicembre 2024, p. 2 punto 3: "Al raggiungimento dei predetti
accordi è condizionata l'erogazione di una quota del trattamento economico
complessivo nella misura di Euro 40 mensili lordi. Tale trattamento,
erogato per 12 mesi, non fa parte della retribuzione normale [...] e non è
utile ai fini del trattamento di fine rapporto. In caso di mancato
raggiungimento dell'accordo, con decorrenza 1° gennaio 2026, sarà
riconosciuto il 50% [...]. Resta facoltà delle parti a livello aziendale di
convertire tale importo in 2 giornate di permesso retribuito."  Flat at
every parametro (AGENS Tabella n. 1, cols. I and L: 40 and 20).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.option_element.rules import (
    with_option_elements,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_SLUG = "autoferrotranvieri-internavigatori"
_OPTION = "integrative_treatment"
_FULL, _HALF = "TRATT_INTEGRATIVO", "TRATT_INTEGRATIVO_50"


def _run(run: PayrollRun, choice: str | None, level: str = "100") -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 27),
            employment=Employment(
                ccnl_id=_SLUG,
                level_code=level,
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
                employment_period=EmploymentPeriod(date(2020, 1, 1)),
                roles=frozenset(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(80),
                options={} if choice is None else {_OPTION: choice},
            ),
            facts=PeriodFacts(events=()),
        )
    )


def _integrative(result: PeriodResult) -> dict[str, Decimal]:
    return {
        item.item_id.removeprefix("allowance_").rsplit("_", 1)[0]: item.amount
        for item in result.pay_items
        if item.item_id.startswith("allowance_TRATT_")
    }


def _notices(result: PeriodResult) -> list[tuple[CalculationStatus, bool]]:
    return [
        (i.status, i.blocks)
        for i in result.issues
        if i.code == "option_integrative_treatment_unstated"
    ]


def _amount(result: PeriodResult, prefix: str) -> Decimal:
    return next(i.amount for i in result.pay_items if i.item_id.startswith(prefix))


@pytest.mark.census("autoferrotranvieri-internavigatori")
@pytest.mark.parametrize("level", ["100", "250"])
def test_without_a_company_agreement_2026_pays_20(level: str) -> None:
    """No choice stated: the default no_agreement, 20 EUR, with a notice."""
    result = _run(PayrollRun.regular(2026, 1), None, level)

    assert _integrative(result) == {_HALF: Decimal("20.00")}
    assert _notices(result) == [(CalculationStatus.PROVISIONAL, False)]


@pytest.mark.census("autoferrotranvieri-internavigatori")
@pytest.mark.parametrize("level", ["100", "250"])
def test_with_the_company_agreement_2026_pays_40(level: str) -> None:
    """The stated agreement pays the whole 40 EUR and no notice."""
    result = _run(PayrollRun.regular(2026, 9), "company_agreement", level)

    assert _integrative(result) == {_FULL: Decimal("40.00")}
    assert _notices(result) == []


def test_the_stated_default_pays_20_without_a_notice() -> None:
    """no_agreement stated: the 20 EUR and no notice."""
    result = _run(PayrollRun.regular(2026, 3), "no_agreement")

    assert _integrative(result) == {_HALF: Decimal("20.00")}
    assert _notices(result) == []


def test_paid_leave_pays_no_cash() -> None:
    """The company parties turned the 20 EUR into two paid days off."""
    result = _run(PayrollRun.regular(2026, 3), "paid_leave")

    assert _integrative(result) == {}
    assert _notices(result) == []


def test_it_is_out_of_the_tfr_and_in_the_inps_base() -> None:
    """Out of the TFR base; the INPS base takes the 40 EUR.

    Parametro 250, above the INPS minimum base: 40 x (9.19% IVS + a third of
    the 0.50% of the TPL solidarity fund) = 3.74 more employee INPS.  The
    TFR accrual does not grow; the 0.50% of the INPS base it is reduced by
    (L. 297/1982 art. 3) takes 40 x 0.50% = 0.20 off it.
    """
    agreed = _run(PayrollRun.regular(2026, 3), "company_agreement", "250")
    leave = _run(PayrollRun.regular(2026, 3), "paid_leave", "250")

    assert _amount(leave, "tfr_") - _amount(agreed, "tfr_") == Decimal("0.20")
    assert _amount(agreed, "inps_employee_") - _amount(leave, "inps_employee_") == (
        Decimal("3.74")
    )


def test_the_fourteenth_month_does_not_pay_it() -> None:
    """12 payments a year: the 14th is the same with or without agreement."""
    agreed = _run(PayrollRun.fourteenth(2026, 6), "company_agreement")
    without = _run(PayrollRun.fourteenth(2026, 6), "paid_leave")

    assert _integrative(agreed) == {}
    assert _amount(agreed, "base_salary_") == _amount(without, "base_salary_")
    assert _amount(agreed, "irpef_") == _amount(without, "irpef_")


def test_before_2026_only_the_company_agreement_pays() -> None:
    """December 2025: 40 with the agreement, nothing without it."""
    ccnl = load_ccnl(_SLUG)
    day = date(2025, 12, 1)

    def paid(stated: dict[str, str]) -> dict[str, Decimal]:
        filtered, _ = with_option_elements(ccnl, "175", stated, day)
        level = filtered.level_by_code("175")
        return {
            a.code: a.monthly.value_at(day)
            for a in level.fixed_allowances
            if a.code in {_FULL, _HALF}
        }

    assert paid({_OPTION: "company_agreement"}) == {_FULL: Decimal("40.00")}
    assert paid({}) == {_HALF: Decimal("0.00")}


def test_every_level_has_both_elements_with_the_edr_flags() -> None:
    """Flat 40 and 20, 12 a year, out of the TFR, absences and indemnities."""
    ccnl = load_ccnl(_SLUG)
    elements = [
        a for lv in ccnl.levels for a in lv.fixed_allowances if a.option == _OPTION
    ]

    assert len(elements) == 2 * len(ccnl.levels)
    assert {a.months_per_year for a in elements} == {12}
    assert {
        (a.tfr_relevant, a.absence_relevant, a.indemnity_relevant) for a in elements
    } == {(False, False, False)}
    assert {(a.code, a.option_choices) for a in elements} == {
        (_FULL, ("company_agreement",)),
        (_HALF, ("no_agreement",)),
    }
    option = ccnl.parameters.employer_options[_OPTION]
    assert option.default == "no_agreement"
    assert set(option.choices) == {"company_agreement", "no_agreement", "paid_leave"}
