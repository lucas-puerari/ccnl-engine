"""The FIS reduction applies to the ordinary FIS shares of apprentices."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.rate.rules import (
    resolve_rates,
    with_employer_facts,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.period.context.agreement.services import load_contract
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sector.loaders import load_year_rules

_D = Decimal


@pytest.mark.parametrize(
    ("months", "ivs", "ordinary", "reduced"),
    [
        (0, "0.015", "54.06", "51.97"),
        (12, "0.03", "77.61", "75.52"),
        (24, "0.10", "187.51", "185.42"),
    ],
)
def test_only_fis_changes_in_each_employer_tier(
    months: int, ivs: str, ordinary: str, reduced: str
) -> None:
    """On EUR 1,570, the employer keeps IVS + 1.61% NASpI and pays 0.20% FIS.

    This is EUR 2.09 less at each tier, after rounding; the worker goes from
    1,570 x (5.84% + 0.16667%) = 94.30 to 1,570 x (5.84% + 0.10%) = 93.26.
    """
    rules = load_year_rules(2026, TaxSector.TERZIARIO, 5)
    apprentice = Apprentice(months)
    old = resolve_rates(rules, apprentice, None)
    found = with_employer_facts(
        rules, EmployerProfile(Headcount(5), fis_reduction=True)
    )
    new = resolve_rates(found, apprentice, None)
    assert old.employer_ivs_rate == new.employer_ivs_rate == _D(ivs)
    assert old.employee_ivs_rate == new.employee_ivs_rate == _D("0.0584")
    assert money(_D(1570) * old.employer_rate) == _D(ordinary)
    assert money(_D(1570) * new.employer_rate) == _D(reduced)
    assert money(_D(1570) * old.employee_rate) == _D("94.30")
    assert money(_D(1570) * new.employee_rate) == _D("93.26")


@pytest.mark.parametrize(
    ("headcount", "reduced", "open_fact"),
    [(5, False, False), (5, None, True), (6, True, False)],
)
def test_the_apprentice_cut_uses_the_same_eligibility_as_the_ordinary_cut(
    headcount: int, reduced: bool | None, *, open_fact: bool
) -> None:
    """No cut when ineligible or while the employer's fact is unstated."""
    rules = load_year_rules(2026, TaxSector.TERZIARIO, headcount)
    found = with_employer_facts(
        rules, EmployerProfile(Headcount(headcount), fis_reduction=reduced)
    )
    assert found.apprentice == rules.apprentice
    assert found.inps is not None
    assert found.inps.fis_reduction_open is open_fact


def test_a_cut_does_not_require_apprentice_rates() -> None:
    """An ordinary sector without apprentice rates still gets its ordinary cut."""
    rules = load_year_rules(2026, TaxSector.TERZIARIO, 5).model_copy(
        update={"apprentice": None}
    )
    found = with_employer_facts(
        rules, EmployerProfile(Headcount(5), fis_reduction=True)
    )
    assert found.apprentice is None
    assert found.inps is not None
    assert rules.inps is not None
    assert found.inps.employee_rate == rules.inps.employee_rate - _D("0.0006667")


def test_the_domestic_model_has_no_fis_cut() -> None:
    """No standard INPS rates are added to the flat domestic model."""
    rules = load_year_rules(2026, TaxSector.LAVORO_DOMESTICO, 1)
    assert (
        with_employer_facts(rules, EmployerProfile(Headcount(1), fis_reduction=True))
        is rules
    )


def test_loading_the_contract_adjusts_the_apprentice_wage_integration_share() -> None:
    """1.5% IVS + 1.61% NASpI + 0.20% FIS gives 3.31% in the first year."""
    apprentice = Apprentice(0)
    contract = load_contract(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(5), fis_reduction=True),
            ccnl_id="commercio-confcommercio",
            level_code="6",
            contract_type=apprentice,
            opening_state=PeriodState.zero(),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
        ),
        bundled_repository(),
    )
    rates = resolve_rates(contract.year_rules, apprentice, None)
    assert rates.employer_rate == _D("0.0331")
    assert rates.employee_rate == _D("0.0594")
