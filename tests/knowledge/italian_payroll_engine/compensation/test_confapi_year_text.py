"""The sums of Unionmeccanica-Confapi due once a year or to a fund.

Level 5 in 2026: 2,195.87 to May and 2,245.87 from June, a scatto 29.64, the
EDR 10.33: 2,285.84 a month.

CCNL of 3 July 2017, art. 42 (p. 119): a thirteenth of the monthly pay, by
twelfths, 'la frazione di mese superiore ai 15 giorni' a month.  Hired on 16
March 10/12 of 2,256.20 (no scatto) = 1,880.17; on 17 March, 15 days, 9/12.
The average of the piecework of the quarter is in it: 0.10 x 173 = 17.30.

Art. 52 (2021, PDF p. 12; 2026, p. 24): 200 of welfare in February, whole for a
part time, not in probation.  Annex on the union quota (2026): 30 in December
of 2026, 2027 and 2028 from who is not a member and has not refused.  Art. 51
(2026, p. 22): EBM Salute 8 a month, 10 from 2027, by the firm.  Art. 50 (2017,
p. 123): Fondapi on minimo, EDR and the quadri allowance, 1.2% of the worker
and 2% of the firm: 2,256.20 x 0.02 = 45.12 and x 0.012 = 27.07.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    PensionFundEnrolment,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.fund.health.models import ContractualFund

pytestmark = pytest.mark.census("metalmeccanico-confapi")


def _fund(code: str) -> ContractualFund:
    funds = load_ccnl("metalmeccanico-confapi").parameters.health_funds
    return next(f for f in funds if f.code == code)


@pytest.mark.parametrize(
    ("hired", "amount"),
    [
        pytest.param(date(2024, 1, 1), "2285.84", id="whole-year"),
        pytest.param(date(2026, 3, 16), "1880.17", id="16-days-count"),
        pytest.param(date(2026, 3, 17), "1692.15", id="15-days-do-not"),
    ],
)
def test_the_thirteenth(hired: date, amount: str) -> None:
    """A twelfth for each month of more than 15 days."""
    assert run(12, hired=hired, thirteenth=True).period_gross == Decimal(amount)


@pytest.mark.parametrize(
    ("year", "month", "week", "amount"),
    [
        pytest.param(2026, 2, None, "200.00", id="february"),
        pytest.param(2026, 2, (20, 40), "200.00", id="part-time"),
        pytest.param(2027, 2, None, "200.00", id="february-2027"),
        pytest.param(2026, 6, None, "0", id="june-2026"),
    ],
)
def test_the_welfare(
    year: int, month: int, week: tuple[int, int] | None, amount: str
) -> None:
    """200 in goods and services, with the February pay."""
    assert paid(run(month, year=year, week=week), "_welfare") == Decimal(amount)


def test_no_welfare_in_the_probation() -> None:
    """In force on 1 February and still in probation."""
    result = run(2, hired=date(2026, 1, 15), probation_until=date(2026, 3, 15))
    assert paid(result, "_welfare") == Decimal(0)


@pytest.mark.parametrize(
    ("day", "code", "side", "month", "share"),
    [
        pytest.param(date(2027, 2, 1), "flexible_benefits", "er", 2, "200", id="w-27"),
        pytest.param(date(2028, 6, 1), "flexible_benefits", "er", 6, "250", id="w-28"),
        pytest.param(date(2026, 12, 1), "union_quota", "ee", 12, "30", id="q-26"),
        pytest.param(date(2028, 12, 1), "union_quota", "ee", 12, "30", id="q-28"),
        pytest.param(date(2029, 12, 1), "union_quota", "ee", 0, "30", id="q-29"),
    ],
)
def test_the_month_of_the_yearly_sums(
    day: date, code: str, side: str, month: int, share: str
) -> None:
    """The month of each year and the sum; month 0 is no month."""
    fund = _fund(code)
    owed = fund.employer if side == "er" else fund.employee
    assert owed is not None
    assert owed.annual is not None
    assert fund.charged_in_month is not None
    assert owed.annual.value_at(day) == Decimal(share)
    assert fund.charged_in_month.value_at(day) == month


def test_the_union_quota_waits_for_the_statement() -> None:
    """December: named by the employer it is withheld, unnamed it is asked."""
    result = run(12, funds=frozenset({"ebm", "ebm_salute", "union_quota"}))
    assert paid(result, "union_quota_2026-12-regular_emp") == Decimal(30)
    assert paid(run(12), "union_quota_2026-12-regular_emp") == Decimal(0)
    asked = {i.code for i in run(12).issues}
    assert "contractual_funds_on_statement" in asked


@pytest.mark.parametrize(
    ("day", "share"),
    [
        pytest.param(date(2026, 12, 31), "8", id="2026"),
        pytest.param(date(2027, 1, 1), "10", id="2027"),
        pytest.param(date(2029, 1, 1), "11", id="2029"),
    ],
)
def test_the_table_of_the_health_fund(day: date, share: str) -> None:
    """The share of the firm in a month."""
    owed = _fund("ebm_salute").employer
    assert owed is not None
    assert owed.monthly is not None
    assert owed.monthly.value_at(day) == Decimal(share)


def test_the_health_fund_of_a_month() -> None:
    """8 in 2026 and 10 in 2027, whatever the hours of the worker."""
    assert paid(run(9), "ebm_salute_2026-09-regular_er") == Decimal(8)
    part_time = run(9, week=(20, 40))
    assert paid(part_time, "ebm_salute_2026-09-regular_er") == Decimal(8)
    assert paid(run(9, year=2027), "ebm_salute_2027-09-regular_er") == Decimal(10)


def test_fondapi() -> None:
    """2% of the firm and 1.2% of the worker, on the minimo and the EDR."""
    fund = PensionFundEnrolment("FONDAPI", Decimal("0.012"), tfr_to_fund=True)
    result = run(9, fund=fund)
    assert paid(result, "pension_fund_employer_2026-09-regular") == Decimal("45.12")
    assert paid(result, "pension_fund_employee_2026-09-regular") == Decimal("27.07")


@pytest.mark.parametrize(
    ("earlier", "scatto"),
    [
        pytest.param(14, "0", id="14-months-before"),
        pytest.param(16, "29.64", id="16-months-before"),
    ],
)
def test_the_earlier_fixed_terms_in_the_scatti(earlier: int, scatto: str) -> None:
    """Art. 4 (2026, p. 12): periods at most twelve months apart are added.

    Hired again on 1 January 2026, eight months to September: with 16 of an
    earlier contract they are 24.
    """
    fact = SeniorityFact(
        months=earlier,
        as_of=date(2026, 1, 1),
        source=SenioritySource.EMPLOYER_RECORDS,
    )
    result = run(9, hired=date(2026, 1, 1), seniority=fact)
    assert paid(result, "seniority_2026-09-regular") == Decimal(scatto)


def test_the_increments_of_the_staff_of_1979() -> None:
    """Pp. 116-118: on the payslip of who was in service on 17 July 1979.

    Hired a day later, the five of the table: 5 x 29.64 = 148.20.
    """

    def _of(hired: date, earned: EarnedIncrements | None) -> PeriodResult:
        fact = SeniorityFact(
            560, date(2026, 9, 1), SenioritySource.PAYSLIP, earned=earned
        )
        return run(9, hired=hired, seniority=fact)

    old = date(1979, 7, 17)
    asked = {i.code for i in _of(old, None).issues}
    stated = _of(old, EarnedIncrements(12, Decimal("250.00")))
    later = _of(date(1979, 7, 18), None)

    assert "frozen_increments_unknown" in asked
    assert paid(stated, "seniority_2026-09-regular") == Decimal("250.00")
    assert paid(later, "seniority_2026-09-regular") == Decimal("148.20")
    assert "frozen_increments_unknown" not in {i.code for i in later.issues}


def test_the_eleven_hours_of_who_was_under_the_parte_prima() -> None:
    """Art. 38 (p. 112): 11 hours and 10 minutes with the pay of December.

    Under the Parte prima on 31 December 2008, hired that month: five scatti.
    (2,245.87 + 10.33 + 5 x 29.64) = 2,404.40; / 173 x 670 / 60 = 155.20.
    """
    result = run(
        12, hired=date(2008, 12, 1), roles=frozenset({"former_part_one_2008"})
    )

    assert [
        i.amount
        for i in result.pay_items
        if i.item_id.startswith("former_part_one_annual")
    ] == [Decimal("155.20")]
