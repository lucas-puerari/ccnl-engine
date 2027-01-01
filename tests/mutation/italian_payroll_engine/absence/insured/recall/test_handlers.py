"""Direct checks of recall indemnity bands and payroll treatment."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.recall.handlers import (
    _handle_military_recall,
    _indemnity,
)
from italian_payroll_engine.absence.insured.recall.inputs import MilitaryRecallEvent
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.term.rules import DailyQuota
from tests.mutation.italian_payroll_engine.absence.insured.public.builders import (
    context,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

_D = Decimal
_FIRST, _LAST = date(2026, 3, 2), date(2026, 3, 4)
_RECALL = MilitaryRecallEvent(date(2026, 1, 4), _LAST)
_PAY = MonthPay(
    MonthlyPayChain(_D(3120), _D(0), ()),
    DailyQuota(DailyDivisorMethod.BY_26, _D(26)),
    2,
    _D(0),
)


@pytest.mark.parametrize(
    ("start", "used", "military", "amount", "missing"),
    [
        (date(2026, 1, 5), 0, None, 420, False),
        (date(2026, 1, 4), 0, None, 280, True),
        (date(2026, 1, 4), 0, _D(1820), 350, False),
        (date(2026, 1, 4), 0, _D(3640), 280, False),
        (date(2026, 1, 4), 0, _D(4000), 280, False),
        (date(2026, 1, 4), 2, _D(1820), 210, False),
    ],
)
def test_only_the_later_days_offset_military_pay(
    start: date,
    used: int,
    military: Decimal | None,
    amount: int,
    *,
    missing: bool,
) -> None:
    """120 per day grows to 140 with extra months, or 70 at half military offset."""
    event = replace(
        _RECALL, started_on=start, full_pay_months_used=used, military_pay=military
    )
    actual, issues = _indemnity(event, (_FIRST, _LAST), _PAY, 2)
    assert actual == _D(amount)
    if missing:
        (issue,) = issues
        assert (issue.code, issue.fact, issue.status, issue.cause, issue.blocks) == (
            "military_pay_unknown",
            "military_pay",
            CalculationStatus.INCOMPLETE,
            IssueCause.FACT,
            True,
        )
    else:
        assert not issues


def _context() -> _EventHandlerCtx:
    """Use the retail recall rule with a controlled daily pay.

    Returns:
        The event context for the March regular run.
    """
    ctx = context()
    insured = ctx.insured
    assert insured is not None
    work = load_ccnl("commercio-confcommercio").work_rules
    assert work is not None
    return replace(
        ctx,
        insured=replace(
            insured,
            rules=work.insured_absence,
            pay=_PAY,
            employed=(_FIRST, date(2026, 3, 31)),
            rule="ccnl/fixture",
            rule_version="1",
        ),
    )


@pytest.mark.parametrize(
    ("category", "advance", "codes"),
    [
        (WorkerCategory.IMPIEGATO, 0, ()),
        (WorkerCategory.OPERAIO, 350, ()),
        (None, 350, ("military_recall_category_unknown",)),
    ],
)
def test_direct_or_advanced_payment(
    category: WorkerCategory | None, advance: int, codes: tuple[str, ...]
) -> None:
    """Deduct the three days; advance only if INPS is not the direct payer."""
    ctx = _context()
    insured = ctx.insured
    assert insured is not None
    result = _handle_military_recall(
        replace(_RECALL, military_pay=_D(1820)),
        replace(ctx, insured=replace(insured, category=category)),
    )
    items = tuple((item.kind, item.amount) for item in result.items)
    assert items == (
        ("absence_deduction", _D(360)),
        *(("maternity_item", _D(350)),) * bool(advance),
    )
    if advance:
        # The indemnity is posted for the three calendar days, ends included.
        assert result.items[1].model_dump()["absence_days"] == _D(3)
    (decision,) = result.decisions
    assert (
        decision.rule,
        decision.rule_version,
        decision.reason_code,
        decision.status,
    ) == ("ccnl/fixture", "1", "ccnl_treatment_applied", CalculationStatus.FINAL)
    assert decision.amount == _D(advance)
    assert decision.inputs["first_day"] == "2026-03-02"
    assert decision.inputs["last_day"] == "2026-03-04"
    assert decision.inputs["deduction"] == _D(360)
    assert decision.inputs["indemnity"] == _D(advance)
    assert decision.inputs["indemnity_advanced"] == ("yes" if advance else "no")
    assert tuple(issue.code for issue in result.issues) == codes
    assert tuple(issue.fact for issue in result.issues) == (
        ("category",) if codes else ()
    )


@pytest.mark.parametrize(
    ("missing", "code"),
    [
        ("pay", "insured_absence_without_daily_quota"),
        ("clause", "military_recall_not_modelled"),
        ("insured", None),
    ],
)
def test_missing_prerequisites(missing: str, code: str | None) -> None:
    """A recall needs an employed span, a deduction base and a CCNL clause."""
    ctx = _context()
    insured = ctx.insured
    assert insured is not None
    if code is None:
        with pytest.raises(InvalidInputError) as caught:
            _handle_military_recall(_RECALL, replace(ctx, insured=None))
        assert (caught.value.code, caught.value.field, caught.value.feature) == (
            "invalid_input",
            "MilitaryRecallEvent",
            "military_recall",
        )
        return
    result = _handle_military_recall(
        _RECALL,
        replace(
            ctx,
            insured=replace(
                insured,
                pay=None if missing == "pay" else _PAY,
                rules=None if missing == "clause" else insured.rules,
            ),
        ),
    )
    (issue,) = result.issues
    assert (issue.code, issue.capability, issue.cause) == (
        code,
        "military_recall",
        IssueCause.RULE,
    )
    assert not result.items
    assert not result.decisions
