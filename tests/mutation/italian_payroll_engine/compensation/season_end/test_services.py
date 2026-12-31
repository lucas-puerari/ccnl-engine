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
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.holiday_bonus.services import (
    HolidayBonusSettlement,
)
from italian_payroll_engine.compensation.season_end.models import SeasonEndRate
from italian_payroll_engine.compensation.season_end.services import season_end_bonus
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import FixedAllowanceEarning
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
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


def _input(worker: Employment, *events: AbsenceEvent) -> PeriodInput:
    """Use the closing month of the seasonal worker.

    Returns:
        The payroll input for the season-end run.
    """
    return PeriodInput(
        run=PayrollRun.regular(2026, 6),
        payment_date=date(2026, 6, 26),
        employment=worker,
        employer=EmployerProfile(headcount=Headcount(20)),
        facts=PeriodFacts(events=events),
        opening_state=PeriodState.zero(),
    )


def _run(worker: Employment = _WORKER, *events: AbsenceEvent) -> PeriodResult:
    return ENGINE.calculate_period(_input(worker, *events))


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
    worker = replace(_WORKER, **changes)  # type: ignore[arg-type]
    ctx = build_context(
        _input(worker).calculation_request(), bundled_repository(), bundled_policies()
    )
    assert season_end_bonus(ctx) == HolidayBonusSettlement()


@pytest.mark.parametrize("case", ["unlisted", "listed", "gap"])
def test_termination_day_selects_the_level_rate(case: str) -> None:
    """Two whole months and six working days over 25: 2.24 x 5.70 = 12.77."""
    events = (
        AbsenceEvent(date(2026, 6, 3), Decimal(8), no_pay_due=True),
        AbsenceEvent(date(2026, 6, 4), Decimal(8), suspends_accrual=True),
        AbsenceEvent(date(2026, 6, 5), Decimal(1), suspends_accrual=False),
    )
    ctx = build_context(
        _input(_WORKER, *events).calculation_request(),
        bundled_repository(),
        bundled_policies(),
    )
    ccnl = ctx.contract.ccnl
    clause = ccnl.parameters.season_end_bonus
    assert clause is not None
    series = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1), valid_until=_ENDED, value=Decimal(5)
            ),
            ValidityPeriod(valid_from=_ENDED, valid_until=None, value=Decimal("5.70")),
        )
    )
    if case == "gap":
        series = TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2026, 6, 10),
                    valid_until=None,
                    value=Decimal("5.70"),
                ),
            )
        )
    rates = (
        SeasonEndRate(levels=("4" if case == "unlisted" else "5",), monthly=series),
    )
    terms = clause.model_copy(update={"rates": rates, "day_divisor": Decimal(25)})
    params = ccnl.parameters.model_copy(update={"season_end_bonus": terms})
    ccnl = ccnl.model_copy(update={"parameters": params, "ruleset": None})
    ctx = replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))
    if case == "gap":
        with pytest.raises(MissingRuleError) as caught:
            season_end_bonus(ctx)
        assert (caught.value.ruleset, caught.value.feature, caught.value.as_of) == (
            "ccnl/aziende-termali-federterme",
            "base_salary",
            _ENDED,
        )
        return
    result = season_end_bonus(ctx)
    if case == "unlisted":
        assert result == HolidayBonusSettlement()
        return
    (item,) = result.items
    (entry,) = result.entries
    assert entry.policy_decision_id is not None
    (decision,) = result.decisions
    assert (item.quantity, result.amount, decision.amount) == (
        Decimal("2.24"),
        Decimal("12.77"),
        Decimal("12.77"),
    )
    assert result.taxed == (True, False, True)
    assert (decision.rule, decision.rule_version, decision.status) == (
        "ccnl/aziende-termali-federterme:parameters.season_end_bonus",
        "2026",
        CalculationStatus.FINAL,
    )
    assert dict(decision.inputs) == {
        "months": Decimal("2.24"),
        "monthly": Decimal("5.70"),
    }
