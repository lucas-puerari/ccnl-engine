"""The CCNL of each category, loaded only when a premium may ask for it."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.capability.rule.time.services import (
    _overtime_rules,
    _supplement_rules,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import NightShiftEvent, OvertimeEvent
from italian_payroll_engine.period.context.agreement.category.services import (
    _premiums_by_category,
)
from italian_payroll_engine.working_time.hourly.services import hourly_terms
from italian_payroll_engine.working_time.inputs import OvertimeKind
from italian_payroll_engine.working_time.subsector.models import SubsectorRules
from tests.mutation.italian_payroll_engine.working_time.category.builders import (
    SUNDAY,
    TERME,
    WEEKDAY,
    context,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_SUNDAY = OvertimeEvent(SUNDAY, Decimal(2), kind=OvertimeKind.REST_DAY)
_WEEKDAY = OvertimeEvent(WEEKDAY, Decimal(2))
_NIGHT = NightShiftEvent(WEEKDAY, hours=Decimal(4))


def _codes(ccnl: CCNL) -> set[str]:
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.time_supplements is not None
    return {b.code for b in ccnl.work_rules.time_supplements.overtime_bands}


def test_each_category_has_the_ccnl_loaded_for_it() -> None:
    """The bands of the column, beside those of both."""
    ctx = context(TERME, "4", _SUNDAY)

    found = dict(ctx.contract.by_category)

    assert list(found) == [_O, _I]
    assert "OT_FESTIVO_OPERAI" in _codes(found[_O])
    assert "OT_FESTIVO_OPERAI" not in _codes(found[_I])
    assert "OT_FESTIVO_IMPIEGATI" in _codes(found[_I])
    assert "OT_DIURNO" in _codes(found[_O]) & _codes(found[_I])


def test_the_hourly_terms_carry_the_premiums_of_the_level_and_roles() -> None:
    """The bands of level 4 only: those of the intermedi are of 2 and 3."""
    ctx = context(TERME, "4", _SUNDAY)

    hourly = hourly_terms(ctx)

    assert [p.category for p in hourly.by_category] == [_O, _I]
    operaio, impiegato = hourly.by_category
    assert {b.code for b in operaio.overtime} == _codes(
        dict(ctx.contract.by_category)[_O]
    ) - {
        "OT_NOTTURNO_INTERMEDI",
        "OT_FESTIVITA_INTERMEDI",
        "OT_FESTIVO_INTERMEDI",
        "OT_FESTIVO_OLTRE_8_INTERMEDI",
    }
    assert "OT_FESTIVO_IMPIEGATI" in _codes(impiegato.ccnl)
    assert impiegato.ccnl.levels == ctx.contract.ccnl.levels
    assert operaio.unstated_role_kinds == frozenset()


def test_the_roles_not_stated_are_carried() -> None:
    """Level 3: the work kinds a band of the intermedi pays."""
    hourly = hourly_terms(context(TERME, "3", _SUNDAY, roles=None))

    assert hourly.by_category[0].unstated_role_kinds == frozenset({
        "night",
        "holiday",
        "night_holiday",
        "rest_day",
    })


@pytest.mark.parametrize(
    ("ccnl", "level", "events", "category"),
    [
        (TERME, "4", (_SUNDAY,), _O),
        (TERME, "6", (_SUNDAY,), None),
        (TERME, "4", (), None),
        ("commercio-confcommercio", "4", (_WEEKDAY,), None),
    ],
    ids=["stated", "level", "no-work", "no-column"],
)
def test_nothing_is_loaded_without_a_question(
    ccnl: str,
    level: str,
    events: tuple[OvertimeEvent, ...],
    category: WorkerCategory | None,
) -> None:
    """The category is known, the month is ordinary or no premium goes by it."""
    ctx = context(ccnl, level, *events, category=category)

    assert ctx.contract.by_category == ()
    assert hourly_terms(ctx).by_category == ()


@pytest.mark.parametrize("omit", ["overtime_bands", "supplement_bands"])
def test_a_column_of_a_sub_sector_counts(omit: str) -> None:
    """Either kind of band can name a category without the other kind."""
    ccnl = load_ccnl(TERME)
    work = ccnl.work_rules
    assert work is not None
    table = work.time_supplements
    assert table is not None
    plain = work.model_copy(update={"time_supplements": None})
    rules = SubsectorRules.model_construct(
        time_supplements=table.model_copy(update={omit: ()})
    )
    named = plain.model_copy(update={"subsector_rules": {"alfa": rules}})

    assert _premiums_by_category(ccnl)
    assert not _premiums_by_category(ccnl.model_copy(update={"work_rules": plain}))
    assert _premiums_by_category(ccnl.model_copy(update={"work_rules": named}))
    assert not _premiums_by_category(ccnl.model_copy(update={"work_rules": None}))


def test_the_rules_applied_leave_out_a_premium_not_paid() -> None:
    """The band of the weekday is a rule of the run, that of the Sunday not."""
    ctx = context(TERME, "4", _SUNDAY, _WEEKDAY)

    codes = [rule for rule, _ in _overtime_rules(ctx)]

    assert [c for c in codes if "overtime_bands" in c] == [
        next(c for c in codes if c.endswith("[OT_DIURNO]"))
    ]
    assert any(c.endswith("hourly_base_method") for c in codes)


def test_the_supplements_applied_leave_out_a_premium_not_paid() -> None:
    """No band of the night without the category, that of the column with it."""
    unknown = context(TERME, "4", _NIGHT)
    operaio = context(TERME, "4", _NIGHT, category=_O)

    assert _supplement_rules(unknown, NightShiftEvent) == ()
    assert any(
        "U_NIGHT_0" in rule for rule, _ in _supplement_rules(operaio, NightShiftEvent)
    )
