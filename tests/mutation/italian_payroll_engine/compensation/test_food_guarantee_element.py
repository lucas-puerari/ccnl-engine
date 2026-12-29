"""The element of the food industry and of its cooperatives, on the payslip.

Art. 51 bis (industry) and art. 5 C (cooperatives): the firms without the
premio per obiettivi pay, level 4, 26.28 a month from 1 January 2023 and
39.42 from 1 January 2027, 'per 12 mensilità' and out of the TFR base.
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
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, Permanent
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_ENGINE = PayrollEngine.bundled()
_INDUSTRY = "alimentari-federalimentare"
_BOTH = ["alimentari-federalimentare", "alimentaristi-cooperative-e016"]


def _run(
    ccnl: str,
    premium: bool | None,
    run: PayrollRun,
    *events: AbsenceEvent,
    contract: Permanent | Apprentice | None = None,
) -> PeriodResult:
    """Return a level 4 run of a firm of 20 workers.

    Returns:
        The result of the run, paid on the 27th of its month.
    """
    return _ENGINE.calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code="4",
                seniority=new_hire(),
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(date(2025, 1, 1)),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), second_level_premium=premium
            ),
            facts=PeriodFacts(events=events, regione="IT-25", comune_belfiore="A005"),
        )
    )


def _element(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if "MANCATA_CONTRATTAZIONE" in i.item_id]


@pytest.mark.parametrize(
    ("year", "amount"), [(2026, "26.28"), (2027, "39.42")], ids=["2026", "2027"]
)
@pytest.mark.parametrize("ccnl", _BOTH)
def test_a_firm_without_the_premium_pays_the_element(
    ccnl: str, year: int, amount: str
) -> None:
    """The amount in force before the renewal, then the one from 2027."""
    result = _run(ccnl, False, PayrollRun.regular(year, 1))

    assert _element(result) == [Decimal(amount)]


@pytest.mark.parametrize("ccnl", _BOTH)
def test_the_premium_replaces_the_element(ccnl: str) -> None:
    """A firm that pays the premium owes nothing, before 2027 and after."""
    for year in (2026, 2027):
        assert _element(_run(ccnl, True, PayrollRun.regular(year, 1))) == []


@pytest.mark.parametrize("ccnl", _BOTH)
def test_an_unstated_premium_blocks_the_month(ccnl: str) -> None:
    """Nothing is paid by default, and the run names the missing fact."""
    result = _run(ccnl, None, PayrollRun.regular(2026, 1))

    assert _element(result) == []
    assert "second_level_premium_unknown" in {i.code for i in result.issues}
    assert "second_level_premium" in {b.detail for b in result.blockers}


@pytest.mark.parametrize("ccnl", _BOTH)
def test_the_thirteenth_does_not_pay_it(ccnl: str) -> None:
    """'per 12 mensilità': the tredicesima is the same with and without."""
    owed, premium = (
        _run(ccnl, stated, PayrollRun.thirteenth(2026, 12)) for stated in (False, True)
    )

    assert _element(owed) == []
    assert owed.period_gross == premium.period_gross


@pytest.mark.parametrize("ccnl", _BOTH)
def test_an_apprentice_is_paid_the_amount_of_the_level_of_the_wage(ccnl: str) -> None:
    """The clause is silent: hired for level 4, paid as level 6, 21.90."""
    run = PayrollRun.regular(2026, 1)

    assert _element(_run(ccnl, False, run, contract=Apprentice(0))) == [
        Decimal("21.90")
    ]


@pytest.mark.census("alimentari-federalimentare")
def test_five_unpaid_days_leave_the_element_whole() -> None:
    """No effect on the other institutes: the deduction is the same.

    The other reading would deduct 26.28 x 5 / 26 = 5.05 more.
    """
    absence = AbsenceEvent(
        date(2026, 3, 2), Decimal(40), end_date=date(2026, 3, 6), working_days=5
    )
    march = PayrollRun.regular(2026, 3)
    owed, premium = (
        _run(_INDUSTRY, stated, march, absence) for stated in (False, True)
    )

    assert _element(owed) == [Decimal("26.28")]
    assert premium.unpaid_absence_deduction > 0
    assert owed.unpaid_absence_deduction == premium.unpaid_absence_deduction
