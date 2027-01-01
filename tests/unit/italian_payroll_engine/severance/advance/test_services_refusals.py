"""When an advance on the TFR cannot be paid or cannot be checked.

A Turismo worker of January 2026 hired in 2020.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent, TfrAdvanceEvent
from italian_payroll_engine.inputs import TfrAdvancePaid, TfrFundBalance, TfrQuotaYtd
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.severance.advance.services import (
    _accrued,
    _check_run,
    _checked,
    pay_tfr,
)
from italian_payroll_engine.severance.advance.tax.rules import AccruedTfr
from italian_payroll_engine.severance.settlement.gap.models import (
    _FUND_UNKNOWN,
    _PERIOD_UNKNOWN,
    _QUOTAS_UNKNOWN,
)
from tests.unit.italian_payroll_engine.severance.builders import settlement_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.severance.settlement.gap.models import _Gap

_EMPTY = TfrFundBalance(2025, Decimal(0), Decimal(0), Decimal(0))


@pytest.mark.parametrize(
    ("month", "kind", "refused"),
    [
        (12, RunKind.REGULAR, True),
        (11, RunKind.REGULAR, False),
        (12, RunKind.THIRTEENTH, False),
    ],
)
def test_no_advance_after_the_december_run_of_the_year(
    month: int, kind: RunKind, refused: bool
) -> None:
    """December revalued the fund without it."""
    runs = (PayrollRunId(2026, month, kind),)
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            cp=CompetencePeriod(year=2026, month=12),
            opening=PeriodState(accrual=EmploymentAccrualState(competence_runs=runs)),
        ),
    )

    if not refused:
        _check_run(ctx)
        return
    with pytest.raises(InvalidInputError, match="December run of 2026") as error:
        _check_run(ctx)
    assert error.value.field == "TfrAdvanceEvent.amount"
    assert error.value.feature == "termination_tfr"


def _without_period() -> RunContext:
    ctx = settlement_context(tfr_fund=_EMPTY)
    return replace(ctx, request=replace(ctx.request, employment_period=None))


@pytest.mark.parametrize(
    ("build", "gap"),
    [
        (_without_period, _PERIOD_UNKNOWN),
        (settlement_context, _FUND_UNKNOWN),
        (lambda: settlement_context(month=3, tfr_fund=_EMPTY), _QUOTAS_UNKNOWN),
    ],
    ids=["period", "fund", "quotas"],
)
def test_the_tfr_accrued_needs_the_period_the_fund_and_the_quotas(
    build: object, gap: _Gap
) -> None:
    """Each missing one is named."""
    ctx = cast("RunContext", build())  # type: ignore[operator]

    assert _accrued(ctx, Decimal(100)) == gap


def test_accrued_tfr_is_reduced_by_advances_from_earlier_runs() -> None:
    """A 50 quota in January and 100 in February, less 40 already paid, leave 110."""
    paid = TfrAdvancePaid(date(2026, 1, 20), Decimal(40))
    opening = PeriodState(
        accrual=EmploymentAccrualState(
            competence_runs=(PayrollRunId(2026, 1, RunKind.REGULAR),),
            tfr_quotas=(TfrQuotaYtd(2026, Decimal(50), (paid,)),),
        ),
    )
    ctx = settlement_context(month=2, tfr_fund=_EMPTY, opening_state=opening)

    accrued = _accrued(ctx, Decimal(100))

    assert isinstance(accrued, AccruedTfr)
    assert accrued.left == Decimal(110)


def test_an_advance_not_checked_is_incomplete_and_says_why() -> None:
    """Paid as stated, with the missing fact of the check."""
    decision, (issue,) = _checked(settlement_context(), Decimal(500), _FUND_UNKNOWN, ())

    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.INCOMPLETE,
        "required_fact_missing",
        Decimal(500),
    )
    assert "accrued" not in decision.inputs
    assert (issue.code, issue.fact, issue.status, issue.blocks) == (
        "tfr_advance_required_fact_missing",
        "tfr_fund",
        CalculationStatus.INCOMPLETE,
        True,
    )
    assert issue.message.startswith("the advance is paid as stated, not checked")
    assert _FUND_UNKNOWN.message in issue.message


def test_a_missing_fund_is_reported_once_even_when_tax_is_also_unknown() -> None:
    """The same missing fund blocks both the advance check and withholding."""
    day = date(2026, 1, 20)
    ctx = settlement_context(events=(TfrAdvanceEvent(day, Decimal(50)),))

    effect = pay_tfr(ctx, Decimal(100), run_to_pension_fund=False)

    assert [issue.code for issue in effect.issues] == [
        "tfr_advance_required_fact_missing"
    ]
    assert [decision.status for decision in effect.decisions] == [
        CalculationStatus.INCOMPLETE,
        CalculationStatus.INCOMPLETE,
    ]


@pytest.mark.parametrize(("amount", "refused"), [("100", False), ("100.01", True)])
def test_an_advance_may_take_the_whole_tfr_accrued_and_no_more(
    amount: str, refused: bool
) -> None:
    """A fund of zero and quotas of 100."""
    ctx = settlement_context(tfr_fund=_EMPTY)
    accrued = _accrued(ctx, Decimal(100))
    assert isinstance(accrued, AccruedTfr)

    if not refused:
        decision, _ = _checked(ctx, Decimal(amount), accrued, ())
        assert (decision.status, decision.inputs["accrued"]) == (
            CalculationStatus.FINAL,
            Decimal(100),
        )
        return
    with pytest.raises(InvalidInputError, match="above the TFR accrued, 100") as e:
        _checked(ctx, Decimal(amount), accrued, ())
    assert e.value.field == "TfrAdvanceEvent.amount"
    assert e.value.feature == "termination_tfr"


def test_other_events_pay_no_advance() -> None:
    """An absence leaves the TFR where it is."""
    ctx = settlement_context(
        tfr_fund=_EMPTY,
        events=(AbsenceEvent(date(2026, 1, 5), Decimal(8)),),
    )

    effect = pay_tfr(ctx, Decimal(100), run_to_pension_fund=False)

    assert (effect.items, effect.decisions, effect.advances) == ((), (), ())


@pytest.mark.parametrize(
    ("first", "quota", "fund"),
    [
        (AbsenceEvent(date(2026, 1, 5), Decimal(8)), Decimal(100), _EMPTY),
        (
            TfrAdvanceEvent(date(2026, 1, 5)),
            Decimal(0),
            TfrFundBalance(2025, Decimal(100), Decimal(0), Decimal(0)),
        ),
    ],
    ids=["absence", "empty-quota"],
)
def test_an_advance_event_is_paid_among_other_events(
    first: AbsenceEvent | TfrAdvanceEvent, quota: Decimal, fund: TfrFundBalance
) -> None:
    """A skipped event does not prevent the next advance from being paid."""
    events = (first, TfrAdvanceEvent(date(2026, 1, 20), Decimal(50)))
    ctx = settlement_context(tfr_fund=fund, events=events)

    effect = pay_tfr(ctx, quota, run_to_pension_fund=False)

    assert [a.amount for a in effect.advances] == [Decimal(50)]
