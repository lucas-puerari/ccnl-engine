"""Direct checks of recall indemnity bands and payroll treatment."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.recall.handlers import (
    _handle_military_recall,
    _indemnity,
)
from italian_payroll_engine.absence.insured.recall.inputs import MilitaryRecallEvent
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.term.rules import DailyQuota
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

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
        assert issue.capability == "military_recall"
    else:
        assert not issues


@pytest.mark.parametrize(
    ("category", "advance", "ask_category"),
    [
        (WorkerCategory.IMPIEGATO, False, False),
        (WorkerCategory.OPERAIO, True, False),
        (None, True, True),
    ],
)
def test_retail_recall_payer_follows_worker_category(
    category: WorkerCategory | None, *, advance: bool, ask_category: bool
) -> None:
    """Commercio art. 182: keep TFR and only advance non-clerks' INPS pay."""
    event = MilitaryRecallEvent(_FIRST, _LAST)
    ctx = event_context(
        _req(3, event, slug="commercio-confcommercio", level="4", category=category)
    )
    effect = _handle_military_recall(event, ctx)
    # Art. 214 takes three twenty-sixths; L. 653/1940 adds both extra twelfths.
    lost = (_D("1781.68") * 3 / 26).quantize(_D(".01"))
    insurer = (lost * 14 / 12).quantize(_D(".01")) if advance else _D(0)
    assert {i.kind: i.amount for i in effect.items} == {
        "absence_deduction": lost,
        **({"maternity_item": insurer} if advance else {}),
    }
    assert [item.item_id for item in effect.items] == (
        ["evt0_abs", "evt0_inps"] if advance else ["evt0_abs"]
    )
    assert (effect.tfr_delta, effect.inps_delta) == (_D(0), -lost)
    (decision,) = effect.decisions
    assert decision.amount == insurer
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "ccnl_treatment_applied"
    assert (decision.inputs["first_day"], decision.inputs["last_day"]) == (
        "2026-03-02",
        "2026-03-04",
    )
    assert decision.inputs["indemnity_advanced"] == ("yes" if advance else "no")
    if advance:
        item = effect.items[1]
        assert item.kind == "maternity_item"
        assert item.absence_days == _D(3)
        assert effect.cover is DayCover.INSURER
    if ask_category:
        (issue,) = effect.issues
        assert (issue.code, issue.fact, issue.blocks) == (
            "military_recall_category_unknown",
            "category",
            True,
        )
        assert issue.capability == "military_recall"
        assert "the run advances it" in issue.message
    else:
        assert not effect.issues


def test_recall_without_daily_quota_is_not_payable() -> None:
    """A recall cannot replace the wages when the CCNL has no daily quota."""
    effect = _handle_military_recall(_RECALL, event_context(_req(3), daily_quota=False))
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        "insured_absence_without_daily_quota",
        "military_recall",
        True,
    )


@pytest.mark.parametrize(
    ("slug", "level", "category"),
    [
        pytest.param(
            "edilizia-ance-impiegati",
            "5",
            WorkerCategory.IMPIEGATO,
            id="no_recall_clause",
        ),
        pytest.param(
            "tabacco-apti", "6", WorkerCategory.OPERAIO, id="no_insured_rules"
        ),
    ],
)
def test_a_missing_recall_clause_never_changes_pay(
    slug: str, level: str, category: WorkerCategory
) -> None:
    """Without a CCNL accrual and TFR rule the recall blocks and posts nothing."""
    event = MilitaryRecallEvent(_FIRST, _LAST)
    ctx = event_context(
        _req(
            3,
            event,
            slug=slug,
            level=level,
            category=category,
        )
    )
    effect = _handle_military_recall(event, ctx)
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.status, issue.cause, issue.blocks) == (
        "military_recall_not_modelled",
        CalculationStatus.INCOMPLETE,
        IssueCause.RULE,
        True,
    )
    assert issue.capability == "military_recall"
    assert "its effect on the accruals and the TFR base" in issue.message


@pytest.mark.parametrize("month", [2, 4], ids=["before_recall", "after_recall"])
def test_recall_outside_the_run_month_names_its_capability(month: int) -> None:
    """A recall that does not touch the run month is rejected as a recall error."""
    event = MilitaryRecallEvent(_FIRST, _LAST)
    ctx = event_context(_req(month, event, slug="commercio-confcommercio", level="4"))
    with pytest.raises(InvalidInputError, match="month it touches") as exc:
        _handle_military_recall(event, ctx)
    assert exc.value.field == "MilitaryRecallEvent"
    assert exc.value.feature == "military_recall"
