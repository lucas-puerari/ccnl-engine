"""The bonus of the end of the season on the payslip of the last month."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import FixedAllowanceEarning
from tests.knowledge.italian_payroll_engine.support import ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_ENDED = date(2026, 6, 9)
_WORKER = Employment(
    ccnl_id="aziende-termali-federterme",
    level_code="5",
    contract_type=FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL),
    employment_period=EmploymentPeriod(date(2026, 4, 1), _ENDED),
)


def _run(worker: Employment = _WORKER, *events: AbsenceEvent) -> PeriodResult:
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 26),
            employment=worker,
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
            opening_state=PeriodState.zero(),
        )
    )


def _item(result: PeriodResult) -> FixedAllowanceEarning:
    (item,) = (
        i
        for i in result.pay_items
        if isinstance(i, FixedAllowanceEarning)
        and i.allowance_code == "PREMIO_FINE_STAGIONE"
    )
    return item


def test_the_line_its_entry_and_its_decision() -> None:
    """1 April to 9 June: 2 months and 8 days over 26, 5.68 x 2.3077 = 13.11."""
    result = _run()
    item = _item(result)
    months = 2 + Decimal(8) / 26
    (entry,) = (e for e in result.ledger_entries if e.source_item_id == item.item_id)
    (decision,) = (
        d for d in result.decisions if d.reason_code == "season_end_bonus_paid"
    )

    assert item.item_id == "season_end_2026-06-regular"
    assert item.source == "Premio di fine stagione"
    assert (item.amount, item.quantity) == (Decimal("13.11"), months)
    assert item.payment_date == entry.payment_date == date(2026, 6, 26)
    assert (entry.account, entry.amount) == (
        AccountKind.CASH_EARNINGS,
        Decimal("13.11"),
    )
    assert decision.capability == "base_salary"
    assert decision.amount == Decimal("13.11")
    assert decision.inputs == {"months": months, "monthly": Decimal("5.68")}
    assert decision.rule.endswith(":parameters.season_end_bonus")
    assert decision.source is not None
    assert "Euro 5,68" in (decision.source.quote or "")


@pytest.mark.parametrize(
    ("unpaid", "suspended", "amount"),
    [(True, False, "12.67"), (False, True, "12.67"), (False, False, "13.11")],
    ids=["no-pay", "suspended", "hours"],
)
def test_the_days_absent_are_no_presence(
    unpaid: bool,
    suspended: bool,
    amount: str,
) -> None:
    """Two days of June absent: 6 days over 26."""
    absence = AbsenceEvent(
        date(2026, 6, 3),
        Decimal(16),
        end_date=date(2026, 6, 4),
        no_pay_due=unpaid,
        suspends_accrual=suspended,
    )

    assert _item(_run(_WORKER, absence)).amount == Decimal(amount)


@pytest.mark.parametrize(
    "changes",
    [
        {"employment_period": None},
        {"employment_period": EmploymentPeriod(date(2026, 4, 1), None)},
        {"employment_period": EmploymentPeriod(date(2026, 4, 1), date(2026, 7, 5))},
        {"contract_type": FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE)},
        {"ccnl_id": "commercio-confcommercio"},
    ],
    ids=["no-period", "no-end", "ends-later", "not-seasonal", "no-clause"],
)
def test_nothing_is_paid(changes: dict[str, object]) -> None:
    """Without the end, the season or the clause."""
    result = _run(replace(_WORKER, **changes))  # type: ignore[arg-type]

    assert not [i for i in result.pay_items if i.item_id.startswith("season_end")]
