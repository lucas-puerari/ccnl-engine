"""The CCNL cap of a fine below the four hours of the law.

Commercio, protocollo operatori di vendita: 10% of a day of pay for an
unjustified absence (art. 7 a), half a day for the other fines (art. 22 point
3).  OV1 in January 2026: 1,719.11 a month over 26 = 66.1196 a day; half
33.06, 10% 6.61; four hours 1,719.11 x 4 / 168 = 40.93.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.inputs import Permanent, WeeklyHours
from italian_payroll_engine.personal_withholding.fine.absence.models import (
    AbsenceFineBand,
    AbsenceFineCap,
)
from italian_payroll_engine.personal_withholding.fine.handlers import (
    _handle_disciplinary_fine,
)
from italian_payroll_engine.personal_withholding.fine.rules import ccnl_cap, daily_pay
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.working_time.hourly.policies import HourlyBase

pytestmark = pytest.mark.census("commercio-confcommercio")

_DAY = date(2026, 1, 15)
_FEATURE = "disciplinary_fine"
_CCNL = load_ccnl("commercio-confcommercio")
_BASE = cast("HourlyBase", SimpleNamespace(monthly=Decimal("1719.11")))
_ABOVE = "disciplinary_fine_above_cap"
_UNSTATED = "disciplinary_fine_reason_unstated"
_PART_TIME = "disciplinary_fine_part_time_day"
_UNCHECKED = "disciplinary_fine_ccnl_cap_unchecked"


def _fine(amount: str, absence: bool | None = None) -> DisciplinaryFineEvent:
    return DisciplinaryFineEvent(_DAY, Decimal(amount), absence)


def _run(
    fine: DisciplinaryFineEvent, weekly_hours: WeeklyHours | None = None
) -> PeriodResult:
    employment = Employment(
        ccnl_id="commercio-confcommercio",
        level_code="OV1",
        seniority=new_hire(),
        contract_type=Permanent(),
        weekly_hours=weekly_hours,
        full_time_weekly_hours=None
        if weekly_hours is None
        else WeeklyHours(Decimal(40)),
    )
    return regular_period(employment=employment, events=(fine,))


def _decision(result: PeriodResult) -> CalculationDecision:
    (decision,) = (d for d in result.decisions if d.capability == _FEATURE)
    return decision


def _issues(result: PeriodResult) -> dict[str, CalculationIssue]:
    return {i.code: i for i in result.issues if i.capability == _FEATURE}


@pytest.mark.parametrize(
    ("amount", "absence", "withheld", "share", "codes"),
    [
        ("33.06", False, "33.06", "0.5", set()),
        ("33.07", False, "33.06", "0.5", {_ABOVE}),
        ("6.61", True, "6.61", "0.1", set()),
        ("6.62", True, "6.61", "0.1", {_ABOVE}),
        ("6.61", None, "6.61", "0.5", set()),
        ("6.62", None, "6.62", "0.5", {_UNSTATED}),
        ("50.00", None, "33.06", "0.5", {_UNSTATED, _ABOVE}),
    ],
)
def test_the_cap_follows_the_reason(
    amount: str, absence: bool | None, withheld: str, share: str, codes: set[str]
) -> None:
    """Half a day, a tenth for an absence, half with a notice when unstated."""
    result = _run(_fine(amount, absence))
    decision = _decision(result)

    assert decision.amount == Decimal(withheld)
    assert decision.inputs == {
        "fine": Decimal(amount),
        "withheld": Decimal(withheld),
        "cap_hours": Decimal(4),
        "cap": Decimal("40.93"),
        "ccnl_cap_share": Decimal(share),
        "ccnl_cap": Decimal("6.61" if absence else "33.06"),
    }
    assert set(_issues(result)) == codes


def test_the_decision_cites_the_clause_of_the_cap() -> None:
    """Art. 7 a) at p. 495 for an absence, art. 22 at p. 505 otherwise."""
    pages = []
    for absence in (True, False):
        source = _decision(_run(_fine("5.00", absence))).source
        assert source is not None
        pages.append(source.page)
    assert pages == ["495", "505"]


def test_the_notices_say_what_is_missing() -> None:
    """The unstated reason names its fact; the excess names the CCNL cap."""
    issues = _issues(_run(_fine("50.00")))

    unstated = issues[_UNSTATED]
    assert unstated.fact == "unjustified_absence"
    assert unstated.blocks is False
    assert unstated.status is CalculationStatus.PROVISIONAL
    assert unstated.cause is IssueCause.FACT
    assert unstated.message == (
        "the CCNL caps the fine for an unjustified absence at 10% of a day of "
        "pay, 6.61, and the event does not say whether the fine of 50.00 is one: "
        "state DisciplinaryFineEvent.unjustified_absence"
    )
    assert issues[_ABOVE].fact is None
    assert issues[_ABOVE].cause is IssueCause.CONDITION
    assert issues[_ABOVE].message == (
        "the fine of 50.00 exceeds 50% of a day of pay, 33.06 (CCNL): 33.06 is "
        "withheld and 16.94 is not"
    )


def test_a_part_time_worker_is_capped_at_the_full_time_day() -> None:
    """6.61, a ceiling: a notice says the cap of the shorter day may be lower."""
    result = _run(_fine("5.00", absence=True), weekly_hours=WeeklyHours(Decimal(20)))
    above = _run(_fine("50.00"), weekly_hours=WeeklyHours(Decimal(20)))
    issues = _issues(result)

    assert _decision(result).amount == Decimal("5.00")
    assert _decision(above).amount == Decimal("33.06")
    assert set(issues) == {_PART_TIME}
    assert set(_issues(above)) == {_PART_TIME, _UNSTATED, _ABOVE}
    assert issues[_PART_TIME].message == (
        "the CCNL cap of 6.61 is measured on a full-time day of pay: the day of "
        "the part-time worker may be shorter and its cap lower"
    )


def _handled(ccnl: CCNL, fine: DisciplinaryFineEvent) -> EventEffect:
    """Handle ``fine`` for an OV1 of ``ccnl`` paid 1,719.11 a month.

    Returns:
        The effect of the event.
    """

    class _Terms(HourlyTerms):
        __slots__ = ()

        def base(self, *_args: object) -> HourlyBase:  # type: ignore[override]
            return cast(
                "HourlyBase",
                SimpleNamespace(monthly=_BASE.monthly, rate=_BASE.monthly / 168),
            )

    terms = _Terms(ccnl=ccnl, level_code="OV1")
    ctx = cast("_EventHandlerCtx", SimpleNamespace(hourly=terms))
    return _handle_disciplinary_fine(fine, ctx)


def test_no_rule_on_the_day_leaves_the_cap_of_the_law() -> None:
    """Without the absence rule the day is unknown: 40.93, and a notice."""
    work = _CCNL.work_rules
    assert work is not None
    bare = work.model_copy(update={"absence_rules": None})
    effect = _handled(
        _CCNL.model_copy(update={"work_rules": bare}), _fine("50.00", absence=True)
    )

    (decision,) = effect.decisions
    assert decision.amount == Decimal("40.93")
    assert decision.source is None
    unchecked, above = effect.issues
    assert (unchecked.code, above.code) == (_UNCHECKED, _ABOVE)
    assert unchecked.message == (
        "the CCNL caps the fine at 10% of a day of pay and has no verified rule "
        "on the day: the fine is checked against four hours of base pay only "
        "(art. 7 c. 4 L. 300/1970)"
    )


def _with_caps(share: str) -> CCNL:
    """Return the CCNL with both caps of the operatori at ``share`` of a day.

    Returns:
        The changed agreement.
    """
    work = _CCNL.work_rules
    assert work is not None
    caps = tuple(
        cap.model_copy(update={"daily_share": Decimal(share)}) for cap in work.fine_caps
    )
    changed = work.model_copy(update={"fine_caps": caps})
    return _CCNL.model_copy(update={"work_rules": changed})


def test_the_law_caps_a_fine_under_a_higher_ccnl_cap() -> None:
    """A whole day of pay, 66.12, is above the four hours: 40.93 holds."""
    effect = _handled(_with_caps("1"), _fine("50.00", absence=True))

    (decision,) = effect.decisions
    assert decision.amount == Decimal("40.93")
    assert decision.inputs["ccnl_cap"] == Decimal("66.12")
    assert decision.source is None
    (issue,) = effect.issues
    assert "four hours of base pay, 40.93" in issue.message


def test_the_law_caps_a_fine_under_a_higher_share_of_the_absence() -> None:
    """A fifth of five days is a whole day, 66.12: the 40.93 of the law holds."""
    work = _CCNL.work_rules
    assert work is not None
    clause = AbsenceFineCap(
        bands=(AbsenceFineBand(days_to=5, share=Decimal("0.2")),),
        provenance=work.fine_caps[0].provenance,
    )
    changed = work.model_copy(update={"absence_fine_cap": clause, "fine_caps": ()})
    effect = _handled(
        _CCNL.model_copy(update={"work_rules": changed}),
        DisciplinaryFineEvent(_DAY, Decimal(50), True, 5),
    )

    (decision,) = effect.decisions
    assert decision.amount == Decimal("40.93")
    assert decision.inputs["ccnl_cap"] == Decimal("66.12")
    assert decision.source is None
    (issue,) = effect.issues
    assert "four hours of base pay, 40.93" in issue.message


def test_the_clause_needs_the_level_and_its_rule() -> None:
    """No agreement, no work rules, another level or a missing cap: none."""
    terms = HourlyTerms(ccnl=_CCNL, level_code="OV2")
    bare = _CCNL.model_copy(update={"work_rules": None})
    work = _CCNL.work_rules
    assert work is not None
    half = tuple(c for c in work.fine_caps if not c.unjustified_absence)
    only_half = _CCNL.model_copy(
        update={"work_rules": work.model_copy(update={"fine_caps": half})}
    )

    clause = ccnl_cap(_fine("1"), terms)
    assert clause is not None
    assert clause.rule.daily_share == Decimal("0.5")
    assert clause.absence_rule is not None
    assert clause.absence_rule.daily_share == Decimal("0.1")
    stated = ccnl_cap(_fine("1", absence=True), terms)
    assert stated is not None
    assert stated.rule.daily_share == Decimal("0.1")
    assert stated.absence_rule is None
    assert ccnl_cap(_fine("1"), HourlyTerms(level_code="OV2")) is None
    assert ccnl_cap(_fine("1"), replace(terms, ccnl=bare)) is None
    assert ccnl_cap(_fine("1"), replace(terms, level_code="4")) is None
    general = ccnl_cap(_fine("1", absence=True), replace(terms, ccnl=only_half))
    assert general is not None
    assert general.rule.daily_share == Decimal("0.5")


def test_the_day_of_pay_needs_the_absence_rule() -> None:
    """A 26th of the month and of the average commissions; none without the rule."""
    terms = HourlyTerms(ccnl=_CCNL, level_code="OV1")

    assert daily_pay(_fine("1"), terms, _BASE) == Decimal("1719.11") / 26
    assert daily_pay(_fine("1"), HourlyTerms(), _BASE) is None
    paid = replace(terms, commission=Decimal(1000))
    assert daily_pay(_fine("1"), paid, _BASE) == Decimal("2719.11") / 26


def test_the_reason_is_a_boolean() -> None:
    """A text is refused, naming the field."""
    with pytest.raises(InvalidInputError) as raised:
        DisciplinaryFineEvent(_DAY, Decimal(5), cast("bool", "yes"))
    assert raised.value.field == "DisciplinaryFineEvent.unjustified_absence"
    assert raised.value.feature == _FEATURE
