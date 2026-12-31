"""The premium of a worker whose category is not known.

Terme art. 24, level 4 hired in January 2018: 1,627.86 / 173.33 = 9.3917 an
hour.  The two hours of Sunday are 28.18 for an operaio (50%), 30.99 for an
impiegato (65%), 18.78 without the premium.  The hours of weekday overtime
are at 40% for both, 26.30.  Laterizi level D, minimo and contingenza 1,895.11 /
174 = 10.8914: eight hours on a public holiday are paid on top, 87.13, and the
premium of 45% (operaio) or 50% (impiegato) is not chosen.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import MissingRequiredFactError, MissingRuleError
from italian_payroll_engine.events import (
    AbsenceEvent,
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    ShiftWorkEvent,
)
from italian_payroll_engine.working_time.category import services
from italian_payroll_engine.working_time.category.models import CategoryPremiums
from italian_payroll_engine.working_time.category.services import (
    PREMIUM_CATEGORY_UNKNOWN,
    _by_category,
    _hour_multiplier,
    _resolved,
    premium_terms,
    resolve_worked_event,
)
from italian_payroll_engine.working_time.hourly.services import hourly_terms
from italian_payroll_engine.working_time.inputs import (
    HolidayWorkKind,
    OvertimeKind,
    ShiftKind,
)
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.results import WorkResolution
from italian_payroll_engine.working_time.tfr.rules import TfrShare
from tests.knowledge.italian_payroll_engine.employment.builders import march_run
from tests.mutation.italian_payroll_engine.working_time.category.builders import (
    LATERIZI,
    SUNDAY,
    TERME,
    WEEKDAY,
    context,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.results import TimeWorkEvent

_D = Decimal
_SUNDAY = OvertimeEvent(SUNDAY, _D(2), kind=OvertimeKind.REST_DAY)
_NIGHT = NightShiftEvent(WEEKDAY, hours=_D(4))
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


def _paid(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if "_evt0" in i.item_id]


def _asked(result: PeriodResult) -> list[str]:
    return [i.capability or "" for i in result.issues if i.code == _CODE]


_CODE = PREMIUM_CATEGORY_UNKNOWN


def test_a_premium_that_differs_is_left_out_and_asks_the_category() -> None:
    """The two hours alone, 18.78, and an incomplete issue naming the fact."""
    result = march_run(TERME, "4", None, _SUNDAY)

    assert _paid(result) == [_D("18.78")]
    (issue,) = (i for i in result.issues if i.code == _CODE)
    assert issue.status is CalculationStatus.INCOMPLETE
    assert (issue.fact, issue.capability) == ("category", "overtime")
    assert issue.message == (
        "the CCNL sets the premium of the rest_day overtime of 2026-03-15 by the "
        "category of the worker, which neither the level nor the request gives: "
        "the hours are paid without it; state Employment.category"
    )
    (decision,) = (d for d in result.decisions if d.reason_code == _CODE)
    assert decision.status is CalculationStatus.INCOMPLETE
    assert decision.capability == "overtime"
    assert decision.rule.endswith(":work_rules.time_supplements")
    assert decision.rule_version != "none"
    assert decision.inputs == {"category": "not_stated"}
    assert decision.amount == _D("18.78")
    assert "category" in {b.detail for b in result.blockers}


@pytest.mark.parametrize(
    ("ccnl", "level", "event", "capability", "work"),
    [
        (TERME, "4", _NIGHT, "night_work", "night work"),
        (
            TERME,
            "4",
            HolidayWorkEvent(SUNDAY, hours=_D(8), kind=HolidayWorkKind.REST_DAY),
            "holiday_work",
            "holiday work",
        ),
        (
            "servizi-postali-appalto-fise",
            "5",
            ShiftWorkEvent(WEEKDAY, hours=_D(8), kind=ShiftKind.NIGHT),
            "shift_work",
            "shift work",
        ),
    ],
    ids=["night", "rest-day", "shift"],
)
def test_a_supplement_that_differs_is_zero(
    ccnl: str, level: str, event: TimeWorkEvent, capability: str, work: str
) -> None:
    """The hours are in the monthly pay: nothing is added to them."""
    ctx = context(ccnl, level, event)
    hourly = hourly_terms(ctx)

    found = resolve_worked_event(event, CCNLOvertimeBands(), hourly)

    assert getattr(found.event, "supplement_amount", None) == 0
    issue = found.issues[-1]
    assert (issue.code, issue.capability) == (_CODE, capability)
    assert f"the premium of the {work} of {event.event_date}" in issue.message
    assert "gives: no supplement is added; state" in issue.message
    (decision,) = found.decisions
    assert decision.capability == capability
    assert decision.amount == 0


def test_the_hours_no_category_settles_are_still_named() -> None:
    """Terme does not say if the rest-day hours are paid on top of the pay."""
    event = HolidayWorkEvent(SUNDAY, hours=_D(8), kind=HolidayWorkKind.REST_DAY)

    stated, unknown = (march_run(TERME, "4", c, event) for c in (_O, None))

    code = "supplement_hours_not_posted"
    assert [i.message for i in unknown.issues if i.code == code] == [
        i.message for i in stated.issues if i.code == code
    ]
    assert code in {i.code for i in unknown.issues}
    assert _asked(unknown) == ["holiday_work"]


@pytest.mark.parametrize("both", [True, False])
def test_only_what_every_category_carries_is_kept(
    monkeypatch: pytest.MonkeyPatch, *, both: bool
) -> None:
    """An issue or a limitation of one category only says nothing of the event."""
    note = CalculationIssue(
        "note", "a note", CalculationStatus.PROVISIONAL, cause=IssueCause.RULE
    )
    amounts = iter([_D(1), _D(2), _D(1), _D(2)])

    def priced(event: NightShiftEvent, *_: object) -> WorkResolution:
        amount = next(amounts)
        has = both or amount == 1
        return WorkResolution(
            replace(event, supplement_amount=amount),
            issues=(note,) if has else (),
            limitations=("a limit",) if has else (),
            apart=_D(10 if amount == 1 else 12),
        )

    monkeypatch.setattr(services, "resolve_work_event", priced)
    hourly = hourly_terms(context(TERME, "4", _NIGHT))
    assert hourly.ccnl is not None
    work = hourly.ccnl.work_rules
    assert work is not None
    ccnl = hourly.ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"supplement_tfr": None})}
    )
    found = _resolved(_NIGHT, CCNLOvertimeBands(), replace(hourly, ccnl=ccnl))
    assert found.apart == _D(10)
    assert found.tfr == TfrShare(not_read=_D(10))
    (decision,) = found.decisions
    assert decision.amount == _D(10)

    kept = ["note"] if both else []
    assert [i.code for i in found.issues] == [*kept, _CODE]
    assert found.limitations == (("a limit",) if both else ())


def test_the_hours_paid_on_top_are_kept() -> None:
    """Laterizi: the 87.13 of the hours of the holiday, whatever the category."""
    event = HolidayWorkEvent(SUNDAY, hours=_D(8), kind=HolidayWorkKind.HOLIDAY)

    result = march_run(LATERIZI, "D", None, event)

    assert _paid(result) == [_D("0.00"), _D("87.13")]
    assert _asked(result) == ["holiday_work"]
    (decision,) = (d for d in result.decisions if d.reason_code == _CODE)
    assert decision.amount == _D("87.13")


def test_a_premium_common_to_the_categories_is_paid() -> None:
    """Row 1 of the table is 40% in both columns: 26.25 and no question."""
    result = march_run(TERME, "4", None, OvertimeEvent(WEEKDAY, _D(2)))

    assert _paid(result) == [_D("26.25")]
    assert _asked(result) == []


def test_two_categories_with_bands_of_their_own_and_one_rate_are_alike() -> None:
    """Laterizi has no band for all: the weekday rate of the two is the same."""
    event = OvertimeEvent(WEEKDAY, _D(2))
    result = march_run(LATERIZI, "D", None, event)

    assert _paid(result) == _paid(march_run(LATERIZI, "D", _O, event))
    assert _paid(result) == _paid(march_run(LATERIZI, "D", _I, event))
    assert _asked(result) == []


def test_a_premium_of_one_category_only_is_asked() -> None:
    """Metalmeccanici artigiani: the Sunday band names the impiegati alone."""
    sunday = HolidayWorkEvent(SUNDAY, hours=_D(4), kind=HolidayWorkKind.SUNDAY)
    result = march_run("metalmeccanico-artigianato", "3", None, sunday)

    assert _paid(result) == [_D("0.00")]
    assert _asked(result) == ["holiday_work"]


@pytest.mark.parametrize(
    "event",
    [
        OvertimeEvent(SUNDAY, _D(2), kind=OvertimeKind.SUNDAY, multiplier=_D("1.5")),
        NightShiftEvent(WEEKDAY, supplement_amount=_D(10)),
        AbsenceEvent(WEEKDAY, _D(2)),
    ],
    ids=["multiplier", "amount", "absence"],
)
def test_a_value_the_caller_states_asks_nothing(event: WorkEvent) -> None:
    """No premium of the CCNL is due: the category changes nothing."""
    assert _asked(march_run(TERME, "4", None, event)) == []


def test_work_no_category_has_a_premium_for_is_refused() -> None:
    """The refusal of the CCNL without a rule stays, with its own message."""
    event = OvertimeEvent(WEEKDAY, _D(2), kind=OvertimeKind.MULTIWEEK)

    with pytest.raises(MissingRuleError, match="no first-tier percentage"):
        march_run(TERME, "4", None, event)


def test_the_role_is_asked_before_the_category() -> None:
    """Level 3 without the roles: the intermedi have a band of their own."""
    with pytest.raises(MissingRequiredFactError, match=r"Employment\.roles"):
        march_run(TERME, "3", None, _SUNDAY, roles=None)


def test_a_month_without_that_work_does_not_change() -> None:
    """The ordinary month raises no question of a premium."""
    assert _asked(march_run(TERME, "4", None)) == []


def _open(*multipliers: str, **facts: object) -> tuple[CCNLOvertimeBands, HourlyTerms]:
    """Return the terms of a worker with one night premium per category.

    Returns:
        Bands without a rate, and hourly terms with a band for each category.
    """
    ctx = context(TERME, "1")
    template = next(
        b
        for b in CCNLOvertimeBands.of(ctx.contract.ccnl, 2026, "1").bands
        if b.code == "OT_DIURNO"
    )
    premiums = tuple(
        CategoryPremiums(
            category,
            ctx.contract.ccnl,
            (
                template.model_copy(
                    update={
                        "rate": template.rate.model_copy(
                            update={
                                "periods": tuple(
                                    p.model_copy(update={"value": _D(rate)})
                                    for p in template.rate.periods
                                )
                            }
                        ),
                        **facts,
                    }
                ),
            ),
        )
        for category, rate in zip((_O, _I), multipliers, strict=True)
    )
    return (
        CCNLOvertimeBands(bank_share=_D("0.5")),
        replace(hourly_terms(ctx), by_category=premiums),
    )


_STATED = OvertimeEvent(WEEKDAY, _D(2), hourly_rate=_D(10))


def test_an_hour_already_in_the_pay_is_not_paid_again() -> None:
    """Bands that pay the premium alone: without it nothing is left."""
    found = resolve_worked_event(_STATED, *_open("0.1", "0.2", hour_paid=False))

    assert getattr(found.event, "multiplier", None) == 0
    assert [i.code for i in found.issues] == [_CODE]


def test_an_hour_one_category_has_paid_apart_is_paid() -> None:
    """Bands that pay the hour: one, and not the lower of the premiums."""
    found = resolve_worked_event(_STATED, *_open("0", "0.2"))

    assert getattr(found.event, "multiplier", None) == 1


def test_a_banked_hour_has_no_premium_left() -> None:
    """The hour goes to the bank: zero is paid, never less."""
    found = resolve_worked_event(replace(_STATED, banked=True), *_open("0.1", "0.2"))

    assert getattr(found.event, "multiplier", None) == 0


def test_the_terms_are_those_of_the_run_without_a_question() -> None:
    """A known category, or an absence, keeps the bands and terms given."""
    bands, hourly = _open("0.1", "0.2")
    known = replace(hourly, by_category=())

    assert premium_terms(_STATED, bands, known) == (bands, known)
    absence = AbsenceEvent(WEEKDAY, _D(2))
    assert premium_terms(absence, bands, hourly) == (bands, hourly)
    assert premium_terms(_STATED, bands, hourly) is None


@pytest.mark.parametrize("count", [1, 2])
def test_the_terms_of_a_category_replace_those_of_the_run(count: int) -> None:
    """Use the first of the equally paid categories and keep other run terms."""
    bands, hourly = _open("0.1", "0.1")
    hourly = replace(hourly, by_category=hourly.by_category[:count])

    found = premium_terms(_STATED, bands, hourly)

    assert found is not None
    assert found[0].bands == hourly.by_category[0].overtime
    assert found[0].bank_share == bands.bank_share
    assert (found[1].by_category, found[1].level_code) == ((), "1")


def test_category_terms_replace_unstated_roles() -> None:
    """The category supplies its own unresolved role kinds, not the run's."""
    bands, hourly = _open("0.1", "0.2")
    first = replace(hourly.by_category[0], unstated_role_kinds=frozenset({"weekday"}))
    bands = replace(bands, unstated_role_kinds=frozenset({"night"}))
    ((selected, terms),) = _by_category(bands, replace(hourly, by_category=(first,)))
    assert selected == replace(
        bands, bands=first.overtime, unstated_role_kinds=frozenset({"weekday"})
    )
    assert terms == replace(hourly, ccnl=first.ccnl, by_category=())


def test_resolved_clears_run_bands_before_pricing_ordinary_hours() -> None:
    """The two hours alone are 20; a run fallback must not add a band warning."""
    bands, hourly = _open("0.1", "0.2")
    resolved = _resolved(
        _STATED, replace(bands, bands=hourly.by_category[0].overtime), hourly
    )
    assert resolved.event == replace(_STATED, multiplier=_D(1))
    assert [issue.code for issue in resolved.issues] == [_CODE]
    (decision,) = resolved.decisions
    assert decision.amount == _D(20)


@pytest.mark.parametrize(
    ("banked", "first", "expected"),
    [
        (False, None, 0),
        (False, "0.99", 0),
        (False, "1", 1),
        (True, "0.99", 1),
    ],
)
def test_hour_multiplier_respects_the_lowest_resolved_multiplier(
    banked: bool,
    first: str | None,
    expected: int,
) -> None:
    """Only a whole hour or a banking election admits the base multiplier."""
    event = replace(_STATED, banked=banked)
    priced = [
        WorkResolution(replace(event, multiplier=None if first is None else _D(first))),
        WorkResolution(replace(event, multiplier=_D("1.10"))),
    ]
    assert _hour_multiplier(event, priced) == _D(expected)
