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
    ShiftKind,
)
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.results import WorkResolution
from italian_payroll_engine.working_time.tfr.models import (
    SupplementTfr,
    SupplementTfrRule,
)
from italian_payroll_engine.working_time.tfr.rules import TfrShare
from tests.unit.italian_payroll_engine.working_time.category.builders import (
    LATERIZI,
    SUNDAY,
    TERME,
    WEEKDAY,
    context,
)

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.results import TimeWorkEvent

_D = Decimal
_NIGHT = NightShiftEvent(WEEKDAY, hours=_D(4))
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


_CODE = PREMIUM_CATEGORY_UNKNOWN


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


def test_regular_holiday_hours_remain_in_tfr_without_the_category_premium() -> None:
    """Laterizi D: 1,895.11 / 174 x 8 rounds to 87.13 of ordinary holiday pay.

    Under an agreement that counts non-occasional premiums, the separately
    paid hours of this regular holiday event count even without its premium.
    """
    event = HolidayWorkEvent(
        SUNDAY, hours=_D(8), kind=HolidayWorkKind.HOLIDAY, regular=True
    )
    hourly = hourly_terms(context(LATERIZI, "D", event))
    assert hourly.ccnl is not None
    work = hourly.ccnl.work_rules
    assert work is not None
    assert work.time_supplements is not None
    provenance = work.time_supplements.hourly_base_provenance
    assert provenance is not None
    rule = SupplementTfrRule(
        overtime=SupplementTfr.EXCLUDED,
        premiums=SupplementTfr.IF_REGULAR,
        provenance=provenance,
    )
    ccnl = hourly.ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"supplement_tfr": rule})}
    )

    found = resolve_worked_event(event, CCNLOvertimeBands(), replace(hourly, ccnl=ccnl))

    assert found.event == replace(event, supplement_amount=_D(0))
    assert found.apart == _D("87.13")
    assert found.tfr == TfrShare(included=_D("87.13"))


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
    """Use the first category: the stated hour plus 10% on that same base."""
    bands, hourly = _open("0.1", "0.1", premium_base=None)
    hourly = replace(hourly, by_category=hourly.by_category[:count])

    found = premium_terms(_STATED, bands, hourly)

    assert found is not None
    assert found[0].bands == hourly.by_category[0].overtime
    assert found[0].bank_share == bands.bank_share
    assert (found[1].by_category, found[1].level_code) == ((), "1")

    paid = resolve_worked_event(_STATED, bands, hourly)
    assert paid.event == replace(_STATED, multiplier=_D("1.10"))
    assert paid.issues == ()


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
    (issue,) = resolved.issues
    assert (issue.code, issue.capability, issue.fact) == (_CODE, "overtime", "category")
    assert issue.status is CalculationStatus.INCOMPLETE
    (decision,) = resolved.decisions
    assert decision.amount == _D(20)
    assert decision.status is CalculationStatus.INCOMPLETE
    assert decision.capability == "overtime"
    assert decision.rule == f"{hourly.ruleset}:work_rules.time_supplements"
    assert decision.inputs == {"category": "not_stated"}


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
