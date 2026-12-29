"""EBAN of the operai agricoli e florovivaisti, art. 7 (CCNL 23 May 2022).

FLAI text, sha256
49ae5803f2081985a0e1a10f64e9019e1b999e808da9d3681eaab24c3dee674c, PDF p. 11:
"0,30 per cento della retribuzione imponibile ai fini previdenziali per gli
operai a tempo indeterminato; 0,60 per cento [...] per gli operai a tempo
determinato".  March 2026, hand-computed:

- OTI Area3: 991.85 and a 26th of it for San Giuseppe, 38.15: 1,030.00 x 0.30% =
  3.09; solidarity 10%: 0.309, 0.31.
- OTI Area3 hired in 2023: one increment of 9.89 (art. 54), 1,001.74 x 27 / 26 =
  1,040.27 x 0.30% = 3.12; solidarity 0.31.
- OTI Area3 with a contratto provinciale paying 169.00 above the minimo
  (territorial element): 1,160.85 x 27 / 26 = 1,205.50 x 0.30% = 3.62;
  solidarity 0.36.
- Apprentice Area1 (counted as an OTI, Allegato 10): 1,458.61 x 27 / 26 =
  1,514.71 x 0.30% = 4.54; solidarity 0.45.
- OTD Area3, 100 hours: 991.85 x 100 / 169 = 586.89 and the terzo elemento
  586.89 x 30.44% = 178.65; (586.89 + 178.65) x 0.60% = 4.59324, 4.59
  (on the hours alone 3.52); solidarity 0.459, 0.46.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    Apprentice,
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_FUNDS = {
    f.code: f
    for f in load_ccnl("operai-agricoli-florovivaisti").parameters.health_funds
}


def _run(
    contract: Permanent | FixedTerm | Apprentice,
    level: str,
    hours: Decimal | None = None,
    hired: int = 2025,
    elements: tuple[SecondLevelElement, ...] = (),
) -> PeriodResult:
    worked = None if hours is None else ContributableHours(hours)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="operai-agricoli-florovivaisti",
                level_code=level,
                seniority=new_hire(hired),
                roles=frozenset(),
                contract_type=contract,
                employment_period=EmploymentPeriod(date(hired, 1, 1)),
                weekly_hours=WeeklyHours(Decimal(39)),
                full_time_weekly_hours=WeeklyHours(Decimal(39)),
                category=WorkerCategory.OPERAIO,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                second_level_elements=elements,
                contractual_funds=frozenset({"eban", "eban_otd"}),
            ),
            facts=PeriodFacts(
                regione="IT-25", comune_belfiore="A005", ordinary_hours_worked=worked
            ),
        )
    )


def _eban(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.replace("_2026-03-regular", ""): i.amount
        for i in result.pay_items
        if i.item_id.startswith("eban")
    }


@pytest.mark.parametrize(
    ("contract", "level", "hours", "expected"),
    [
        (Permanent(), "Area3", None, {"eban_er": "3.09", "eban_solidarity": "0.31"}),
        (
            Apprentice(months_elapsed=6),
            "Area1",
            None,
            {"eban_er": "4.54", "eban_solidarity": "0.45"},
        ),
        (
            FixedTerm(renewals=0),
            "Area3",
            Decimal(100),
            {"eban_otd_er": "4.59", "eban_otd_solidarity": "0.46"},
        ),
    ],
    ids=["oti", "apprentice", "otd"],
)
@pytest.mark.census("operai-agricoli-florovivaisti")
def test_eban_on_the_pay_of_the_run(
    contract: Permanent | FixedTerm | Apprentice,
    level: str,
    hours: Decimal | None,
    expected: dict[str, str],
) -> None:
    """One EBAN rate by contract, the OTD's on its terzo elemento too."""
    assert _eban(_run(contract, level, hours)) == {
        k: Decimal(v) for k, v in expected.items()
    }


def test_the_provincial_wage_is_in_the_base() -> None:
    """The excess of the contratto provinciale is taxable pay too."""
    cpl = SecondLevelElement(
        code="cpl",
        monthly=Decimal("169.00"),
        agreement=SecondLevelAgreement.TERRITORIAL,
        valid_from=date(2025, 1, 1),
    )
    assert _eban(_run(Permanent(), "Area3", elements=(cpl,))) == {
        "eban_er": Decimal("3.62"),
        "eban_solidarity": Decimal("0.36"),
    }


def test_the_seniority_is_in_the_base() -> None:
    """The increments are taxable pay: they enter the EBAN base."""
    assert _eban(_run(Permanent(), "Area3", hired=2023)) == {
        "eban_er": Decimal("3.12"),
        "eban_solidarity": Decimal("0.31"),
    }


@pytest.mark.parametrize(
    ("contract", "oti", "otd"),
    [
        (Permanent(), False, True),
        (Apprentice(months_elapsed=1), False, True),
        (FixedTerm(), True, False),
    ],
    ids=["permanent", "apprentice", "fixed-term"],
)
def test_each_rate_covers_its_contracts(
    contract: Permanent | FixedTerm | Apprentice, oti: bool, otd: bool
) -> None:
    """The OTI fund leaves out the fixed terms, the OTD fund the others."""
    assert _FUNDS["eban"].excludes_contract(contract) is oti
    assert _FUNDS["eban_otd"].excludes_contract(contract) is otd


def test_a_fund_for_every_contract_leaves_none_out() -> None:
    """Neither permanent_only nor fixed_term_only: every contract is covered."""
    fund = _FUNDS["eban"].model_copy(update={"permanent_only": False})
    assert not fund.fixed_term_only
    assert not fund.excludes_contract(FixedTerm())
    assert not fund.excludes_contract(Permanent())
