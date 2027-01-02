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

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.personal_withholding.fine.absence.models import (
    AbsenceFineBand,
    AbsenceFineCap,
)
from italian_payroll_engine.personal_withholding.fine.handlers import (
    _handle_disciplinary_fine,
)
from italian_payroll_engine.personal_withholding.fine.rules import ccnl_cap, daily_pay
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
    from italian_payroll_engine.working_time.hourly.policies import HourlyBase

pytestmark = pytest.mark.census("commercio-confcommercio")

_DAY = date(2026, 1, 15)
_FEATURE = "disciplinary_fine"
_CCNL = load_ccnl("commercio-confcommercio")
_BASE = cast("HourlyBase", SimpleNamespace(monthly=Decimal("1719.11")))
_ABOVE = "disciplinary_fine_above_cap"
_UNCHECKED = "disciplinary_fine_ccnl_cap_unchecked"


def _fine(amount: str, absence: bool | None = None) -> DisciplinaryFineEvent:
    return DisciplinaryFineEvent(_DAY, Decimal(amount), absence)


def _handled(
    ccnl: CCNL, fine: DisciplinaryFineEvent, *, part_time: bool = False
) -> EventEffect:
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

    terms = _Terms(ccnl=ccnl, level_code="OV1", part_time=part_time)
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


def test_a_lower_ccnl_cap_holds_and_the_absence_is_asked_about() -> None:
    """Half a day, 33.06, under the 40.93; above 6.61 the reason matters."""
    effect = _handled(_CCNL, _fine("20.00"))

    (decision,) = effect.decisions
    assert decision.amount == Decimal("20.00")
    assert decision.inputs["ccnl_cap"] == Decimal("33.06")
    assert decision.inputs["ccnl_cap_share"] == Decimal("0.5")
    assert decision.source is not None
    (issue,) = effect.issues
    assert (issue.code, issue.fact) == (
        "disciplinary_fine_reason_unstated",
        "unjustified_absence",
    )
    assert "6.61, and the event does not say whether the fine of 20.00" in (
        issue.message
    )


def test_a_fine_within_the_cap_of_an_absence_is_not_asked_about() -> None:
    """At 6.61 either reason allows it."""
    assert _handled(_CCNL, _fine("6.61")).issues == []


def test_an_absence_of_unstated_days_asks_for_them() -> None:
    """A twentieth of the day for one day of absence is 3.31: 5.00 passes it."""
    work = _CCNL.work_rules
    assert work is not None
    clause = AbsenceFineCap(
        bands=(AbsenceFineBand(days_to=5, share=Decimal("0.05")),),
        provenance=work.fine_caps[0].provenance,
    )
    changed = work.model_copy(update={"absence_fine_cap": clause})

    effect = _handled(
        _CCNL.model_copy(update={"work_rules": changed}), _fine("5.00", absence=True)
    )

    (issue,) = effect.issues
    assert (issue.code, issue.fact) == (
        "disciplinary_fine_reason_unstated",
        "absence_days",
    )
    assert "3.31, and the event does not say its days" in issue.message


@pytest.mark.parametrize(
    ("hours", "codes"),
    [(None, ["disciplinary_fine_part_time_day"]), (Decimal(2), [])],
    ids=["share-of-a-day", "hours"],
)
def test_a_part_time_day_may_be_shorter(
    hours: Decimal | None, codes: list[str]
) -> None:
    """Only a share of a day is measured on the full-time day of pay."""
    work = _CCNL.work_rules
    assert work is not None
    update = {"hours": hours, "daily_share": None if hours else Decimal("0.5")}
    caps = tuple(cap.model_copy(update=update) for cap in work.fine_caps)
    changed = work.model_copy(update={"fine_caps": caps})

    effect = _handled(
        _CCNL.model_copy(update={"work_rules": changed}),
        _fine("5.00", absence=False),
        part_time=True,
    )

    assert [issue.code for issue in effect.issues] == codes


def test_a_fine_above_the_ccnl_cap_is_cut_to_it() -> None:
    """35.00 is within the 40.93 of the law and above half a day, 33.06."""
    effect = _handled(_CCNL, _fine("35.00", absence=False))

    (decision,) = effect.decisions
    assert decision.amount == Decimal("33.06")
    work = _CCNL.work_rules
    assert work is not None
    (half,) = (c for c in work.fine_caps if not c.unjustified_absence)
    assert decision.source == half.provenance.location
    (issue,) = effect.issues
    assert issue.code == _ABOVE
    assert "50% of a day of pay, 33.06 (CCNL)" in issue.message


@pytest.mark.parametrize(
    ("hours", "withheld", "of_ccnl"),
    [
        pytest.param("3", "30.70", True, id="under-the-law"),
        pytest.param("4", "40.93", False, id="as-the-law"),
        pytest.param("5", "40.93", False, id="over-the-law"),
    ],
)
def test_a_cap_in_hours_holds_only_under_the_four_of_the_law(
    hours: str, withheld: str, of_ccnl: bool
) -> None:
    """1,719.11 / 168 = 10.2328 an hour: three are 30.70, four 40.93."""
    work = _CCNL.work_rules
    assert work is not None
    caps = tuple(
        cap.model_copy(update={"daily_share": None, "hours": Decimal(hours)})
        for cap in work.fine_caps
    )
    changed = work.model_copy(update={"fine_caps": caps})
    effect = _handled(
        _CCNL.model_copy(update={"work_rules": changed}), _fine("50.00", absence=False)
    )

    (decision,) = effect.decisions
    assert decision.amount == Decimal(withheld)
    assert decision.status is CalculationStatus.FINAL
    assert decision.inputs["cap_hours"] == Decimal(4)
    assert decision.inputs["cap"] == Decimal("40.93")
    assert decision.inputs["ccnl_cap_hours"] == Decimal(hours)
    assert "ccnl_cap_share" not in decision.inputs
    assert (decision.source is not None) is of_ccnl
