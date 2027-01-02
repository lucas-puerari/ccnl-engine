"""Alimentari arts. 74, 74 ter and 74 quater, PDF pp. 154-157.

Art. 74: "l'1,50%, a decorrere dal 1° gennaio 2025, a carico dell'azienda e
l'1% a carico del lavoratore da commisurare alla retribuzione assunta a base
per la determinazione del T.F.R."; "il 100% del T.F.R. del lavoratore
aderente di prima occupazione successiva al 28 aprile 1993".  Level 3
operaio, January 2026, TFR base 2184.22: employer 32.76, worker 21.84,
solidarity 10% of 32.76 = 3.28, TFR 2184.22 / 13.5 = 161.79 less the 0.50%
IVS of 2184 (10.92) = 150.87.

Art. 74 ter: "l'onere annuo complessivo a carico dell'azienda ... per
ciascun lavoratore a tempo indeterminato, in euro 30".

Art. 74 quater: workers "a tempo indeterminato e a tempo determinato con
durata del rapporto pari o superiore a nove mesi nell'arco dell'anno
solare"; "12 euro al mese per 12 mensilità ... incrementato di 4 euro/mese a
partire dal 1° gennaio 2025"; "A far data dal 1° giugno 2029 ... ulteriori 2
euro mensili ... a carico del lavoratore dipendente, dietro espressa volontà
dello stesso".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollEngine, PayrollRun, PeriodInput
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.apprentice.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.inputs import (
    ContributionHistory,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.results import AccountKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.models import ContractualFund

_CCNL = "alimentari-federalimentare"
_PERMANENT = Permanent()
_NO_PENSION = NoPensionFund()
_ALL_FUNDS = frozenset({"fasa", "cassa_maternita", "rischio_vita", "bilateralita"})


def _fund(code: str) -> ContractualFund:
    return next(f for f in load_ccnl(_CCNL).parameters.health_funds if f.code == code)


@pytest.mark.census("alimentari-federalimentare")
def test_the_alifond_contributions_and_the_whole_tfr() -> None:
    """1.50% of the employer, 1% of the worker, the TFR to the fund."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50), subsector="carni"),
            period_id=PeriodId(year=2026, month=1),
            payment_date=date(2026, 1, 27),
            ccnl_id=_CCNL,
            level_code="3",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            pension_fund=PensionFundEnrolment(
                "ALIFOND", Decimal("0.01"), tfr_to_fund=True
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)

    assert {
        i.item_id.removesuffix("_2026-01-regular"): i.amount
        for i in result.pay_items
        if i.item_id.startswith(("pension_", "tfr_"))
    } == {
        "pension_fund_employee": Decimal("21.84"),
        "pension_fund_employer": Decimal("32.76"),
        "pension_solidarity": Decimal("3.28"),
        "tfr": Decimal("150.87"),
    }


@pytest.mark.census("alimentari-federalimentare")
def test_the_life_insurance_costs_30_euro_a_year() -> None:
    """30 EUR a year of the employer, for the permanent workers alone."""
    fund = _fund("rischio_vita")
    assert fund.employer is not None
    annual = fund.employer.annual
    assert annual is not None

    assert annual.value_at(date(2026, 1, 1)) == Decimal(30)
    assert fund.permanent_only


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("on", "employer", "employee"),
    [
        (date(2024, 6, 1), Decimal(12), Decimal(0)),
        (date(2026, 1, 1), Decimal(16), Decimal(0)),
        (date(2029, 6, 1), Decimal(16), Decimal(2)),
    ],
    ids=["2024", "from-2025", "from-june-2029"],
)
def test_the_fasa_contributions(on: date, employer: Decimal, employee: Decimal) -> None:
    """12 EUR, 16 EUR from 2025, the worker's 2 EUR by choice from June 2029."""
    fund = _fund("fasa")
    assert fund.employer is not None
    assert fund.employer.monthly is not None
    assert fund.employee is not None
    assert fund.employee.monthly is not None

    assert fund.employer.monthly.value_at(on) == employer
    assert fund.employee.monthly.value_at(on) == employee
    assert fund.opt_in_from == date(2029, 6, 1)
    assert not fund.permanent_only
    assert (fund.minimum_fixed_term_months, fund.fixed_term_months_in_year) == (9, True)


def _january(
    *,
    contract: Apprentice | Permanent | FixedTerm = _PERMANENT,
    ends: date | None = None,
    hours: int = 40,
    funds: frozenset[str] | None = frozenset(),
    pension: PensionFundEnrolment | NoPensionFund = _NO_PENSION,
    first_insured: date = date(2026, 1, 1),
    level: str = "3",
) -> PeriodResult:
    hired = date(2026, 1, 1)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code=level,
                contract_type=contract,
                contribution_history=ContributionHistory(first_insured),
                employment_period=EmploymentPeriod(hired, ends),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=pension,
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(Decimal(hours)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
                category=WorkerCategory.OPERAIO,
            ),
            employer=EmployerProfile(
                headcount=Headcount(50), subsector="carni", contractual_funds=funds
            ),
        )
    )


@pytest.mark.census("alimentari-federalimentare")
def test_the_employer_funds_post_their_monthly_shares() -> None:
    """Arts. 74 quater and quinquies, pp. 157-158: 3.50 + 1 and 2 + 0.50."""
    result = _january(funds=_ALL_FUNDS)
    paid = {
        item.item_id.removesuffix("_2026-01-regular_er"): item.amount
        for item in result.pay_items
        if item.item_id.endswith("_2026-01-regular_er")
    }
    assert paid == {
        "fasa": Decimal(16),
        "cassa_maternita": Decimal("4.50"),
        "rischio_vita": Decimal("2.50"),
        "bilateralita": Decimal("2.50"),
    }


@pytest.mark.census("alimentari-federalimentare")
def test_nonadherent_employer_pays_one_edr_outside_tfr() -> None:
    """Art. 74 bis: EUR 20 outside TFR pay, but IVS rises by 20 x 0.005."""
    result = _january()
    covered = _january(funds=_ALL_FUNDS)
    amounts = {item.item_id: item.amount for item in result.pay_items}
    assert amounts["fasa_element_2026-01-regular"] == Decimal(20)
    assert not any(
        line.account is AccountKind.BILATERAL_FUND_EMPLOYER
        for line in result.ledger_entries
    )
    assert amounts["tfr_2026-01-regular"] == Decimal("150.77")
    assert next(
        item.amount
        for item in covered.pay_items
        if item.item_id == "tfr_2026-01-regular"
    ) == Decimal("150.87")


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("contract", "hours", "expected"),
    [
        (Permanent(), 20, "10.00"),
        (
            Apprentice(
                0,
                programme=ApprenticeshipProgramme.FIRST_LEVEL,
                track="qualifica",
                school_year=2,
                hours=DualHours(Decimal(0), Decimal(0), Decimal(80)),
            ),
            20,
            "5.50",
        ),
    ],
    ids=["half-time", "half-time-apprentice"],
)
def test_the_edr_follows_the_hours_and_apprentice_rate(
    contract: Apprentice | Permanent, hours: int, expected: str
) -> None:
    """Art. 74 bis, p. 156: EUR 20 x 20/40, then x 55% for a qualifica year 2."""
    result = _january(contract=contract, hours=hours, level="3A")
    assert next(
        item.amount
        for item in result.pay_items
        if item.item_id == "fasa_element_2026-01-regular"
    ) == Decimal(expected)


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("share", "fund_tfr"),
    [("0.2894", "43.66"), ("1", "150.87")],
    ids=["ordinary-share", "elects-whole-tfr"],
)
def test_pre_1993_member_can_transfer_part_or_all_tfr(
    share: str, fund_tfr: str
) -> None:
    """Art. 74 and Annex 34: 28.94% of 150.87, or the whole 150.87 by choice."""
    result = _january(
        funds=_ALL_FUNDS,
        first_insured=date(1993, 4, 28),
        pension=PensionFundEnrolment(
            "ALIFOND", Decimal("0.01"), tfr_to_fund=True, tfr_share=Decimal(share)
        ),
    )
    assert [
        line.amount
        for line in result.ledger_entries
        if line.account is AccountKind.PENSION_FUND_TFR
    ] == [Decimal(fund_tfr)]


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("ends", "hours", "funds", "expected"),
    [
        (date(2026, 6, 30), 40, frozenset(), {"fasa_element": "20"}),
        (date(2026, 6, 30), 20, frozenset(), {"fasa_element": "10.00"}),
        (date(2026, 9, 29), 40, frozenset(), {"fasa_element": "20"}),
        (date(2026, 9, 30), 40, frozenset(), {"fasa_element": "20"}),
        (date(2026, 6, 30), 40, _ALL_FUNDS, {}),
        (
            date(2026, 9, 30),
            40,
            _ALL_FUNDS,
            {"fasa_er": "16", "fasa_solidarity": "1.60"},
        ),
    ],
    ids=["short", "half-time", "a-day-short", "nine-months", "short-paid", "fund"],
)
def test_a_short_fixed_term_of_a_nonadherent_firm_has_the_edr(
    ends: date, hours: int, funds: frozenset[str], expected: dict[str, str]
) -> None:
    """Art. 74 bis, p. 155: the 20 euro go "a ciascun lavoratore".

    FASA covers the fixed terms of nine months or more (art. 74 quater, p. 157):
    a firm that pays the funds owes nothing for a shorter one, a firm that does
    not owes the 20 euro, 10 to a half time (p. 156).
    """
    result = _january(contract=FixedTerm(), ends=ends, hours=hours, funds=funds)
    found = {
        i.item_id.replace("_2026-01-regular", ""): i.amount
        for i in result.pay_items
        if i.item_id.startswith(("fasa", "cassa_", "rischio", "bilateralita"))
    }
    assert found == {code: Decimal(amount) for code, amount in expected.items()}


@pytest.mark.census("alimentari-federalimentare")
def test_an_unstated_choice_leaves_the_short_term_open() -> None:
    """Nothing is posted until the employer says whether it pays the funds."""
    result = _january(contract=FixedTerm(), ends=date(2026, 6, 30), funds=None)
    assert not any(i.item_id.startswith("fasa") for i in result.pay_items)
    (issue,) = [i for i in result.issues if i.code == "contractual_funds_unknown"]
    assert issue.fact == "contractual_funds"
