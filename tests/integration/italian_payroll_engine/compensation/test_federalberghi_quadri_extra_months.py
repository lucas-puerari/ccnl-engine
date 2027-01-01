"""Turismo art. 145: an element paid 12 times does not absorb the extra months.

The Quadri allowance (A 75, B 70) is 'assorbibile fino a concorrenza dai
trattamenti economici individuali': an element the worker is paid only in
the twelve ordinary months absorbs it there, and the 13th and 14th keep it
whole (maintainer decision of 2026-12-07, worker-favourable reading).
"""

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
)
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.run.models import RunKind
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_CCNLS = ("turismo-federalberghi", "turismo-federalberghi-alberghi-minori")


def _allowance(
    ccnl_id: str,
    run: PayrollRun,
    *,
    extra_months: bool,
    weekly: str = "40",
    monthly: str = "100.00",
) -> tuple[Decimal, Decimal]:
    """Run a level A quadro with one individual element.

    Returns:
        The allowance and the element the run pays.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="A",
                category=WorkerCategory.QUADRO,
                seniority=new_hire(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 1, 1)),
                weekly_hours=WeeklyHours(Decimal(weekly)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
                individual_elements=(
                    IndividualElement(
                        code="superminimo",
                        monthly=Decimal(monthly),
                        extra_months=extra_months,
                    ),
                ),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(regione="IT-25", comune_belfiore="A005"),
        )
    )
    items = result.pay_items
    allowance = sum(
        (i.amount for i in items if "IND_FUNZIONE_QUADRI" in i.item_id), Decimal(0)
    )
    element = sum((i.amount for i in items if "superminimo" in i.item_id), Decimal(0))
    return allowance, element


@pytest.mark.parametrize("ccnl_id", _CCNLS)
@pytest.mark.parametrize(
    "run", [PayrollRun.thirteenth(2026, 12), PayrollRun.fourteenth(2026, 6)]
)
def test_twelve_month_element_leaves_the_extra_month_whole(
    ccnl_id: str, run: PayrollRun
) -> None:
    """A 75, element of 100 paid 12 times: the extra month pays 75, not 0."""
    assert _allowance(ccnl_id, run, extra_months=False) == (
        Decimal("75.00"),
        Decimal(0),
    )


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_fourteen_month_element_absorbs_the_extra_month(ccnl_id: str) -> None:
    """The same element paid in the extra months absorbs them too: 75 - 100 < 0."""
    run = PayrollRun.thirteenth(2026, 12)
    paid = _allowance(ccnl_id, run, extra_months=True)
    assert paid == (Decimal("0.00"), Decimal("100.00"))


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_regular_month_is_absorbed_by_every_element(ccnl_id: str) -> None:
    """The ordinary month pays max(75, 100) = 100 whatever the element's months.

    The element paid 12 times gives up the 75 it absorbs: allowance 75 and
    element 25, the same 100 as allowance 0 and element 100.
    """
    run = PayrollRun.regular(2026, 3)
    twelve = _allowance(ccnl_id, run, extra_months=False)
    fourteen = _allowance(ccnl_id, run, extra_months=True)
    assert twelve == (Decimal("75.00"), Decimal("25.00"))
    assert fourteen == (Decimal("0.00"), Decimal("100.00"))


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_partial_absorption_in_the_regular_month(ccnl_id: str) -> None:
    """Element of 30 paid 12 times: 75 in all in the ordinary month and the 13th."""
    regular = _allowance(
        ccnl_id, PayrollRun.regular(2026, 3), extra_months=False, monthly="30.00"
    )
    extra = _allowance(
        ccnl_id, PayrollRun.thirteenth(2026, 12), extra_months=False, monthly="30.00"
    )
    assert regular == (Decimal("75.00"), Decimal("0.00"))
    assert extra == (Decimal("75.00"), Decimal(0))


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_part_time_extra_month(ccnl_id: str) -> None:
    """Half time: 75 x 20/40 = 37.50 in the 13th."""
    run = PayrollRun.thirteenth(2026, 12)
    paid = _allowance(ccnl_id, run, extra_months=False, weekly="20")
    assert paid == (Decimal("37.50"), Decimal(0))


@pytest.mark.parametrize(
    ("ccnl_id", "thirteenth", "fourteenth"),
    [
        ("turismo-federalberghi", "610.49", "1831.46"),
        ("turismo-federalberghi-alberghi-minori", "607.65", "1822.94"),
    ],
)
def test_termination_ratei_keep_the_allowance(
    ccnl_id: str, thirteenth: str, fourteenth: str
) -> None:
    """Leaving on 31 March 2026, element of 100 paid 12 times.

    Level A paga base 2,366.94 + allowance 75 = 2,441.94: the 13th ratei
    3/12 = 610.485 -> 610.49, the 14th ratei (July 2025 - March 2026) 9/12
    = 1,831.455 -> 1,831.46; small hotels 2,355.58 + 75 = 2,430.58, 607.645
    -> 607.65 and 1,822.935 -> 1,822.94.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun(run_kind=RunKind.TERMINATION, month=3, year=2026),
            payment_date=date(2026, 3, 31),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="A",
                category=WorkerCategory.QUADRO,
                seniority=new_hire(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 1, 1), date(2026, 3, 31)),
                individual_elements=(
                    IndividualElement(
                        code="superminimo", monthly=Decimal(100), extra_months=False
                    ),
                ),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(regione="IT-25", comune_belfiore="A005"),
        )
    )
    paid = {i.item_id: i.amount for i in result.pay_items}
    assert paid["extra_month_thirteenth_2026-03-termination"] == Decimal(thirteenth)
    assert paid["extra_month_fourteenth_2026-03-termination"] == Decimal(fourteenth)
