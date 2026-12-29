"""The training hours outside the working time: input and CCNL rule.

Turismo apprendistato 2012 art. 6 c. 3 and FIPE art. 65 c. 3: "le ore di
formazione saranno retribuite, fermo restando che le stesse non rientrano
nel computo dell'orario di lavoro".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import TrainingHoursEvent
from italian_payroll_engine.working_time.training.handlers import _rule

_DAY = date(2026, 3, 10)


@pytest.mark.parametrize("hours", [Decimal("0.5"), Decimal(744)])
def test_the_hours_of_a_month(hours: Decimal) -> None:
    """Above 0 and at most a month of 31 days."""
    assert TrainingHoursEvent(_DAY, hours).hours == hours


@pytest.mark.parametrize("hours", [Decimal(0), Decimal(745), Decimal("NaN")])
def test_hours_out_of_range_are_refused(hours: Decimal) -> None:
    """No hours, or more than the month holds."""
    with pytest.raises(InvalidInputError, match=r"TrainingHoursEvent\.hours"):
        TrainingHoursEvent(_DAY, hours)


def test_the_day_must_be_a_date() -> None:
    """A string is not a day."""
    with pytest.raises(InvalidInputError, match="event_date"):
        TrainingHoursEvent("2026-03-10", Decimal(1))  # type: ignore[arg-type]


def _ctx(ccnl: object, apprentice: bool = True) -> SimpleNamespace:
    return SimpleNamespace(hourly=SimpleNamespace(ccnl=ccnl, apprentice=apprentice))


@pytest.mark.parametrize(
    "ccnl_id", ["turismo-federalberghi", "pubblici-esercizi-fipe-angem"]
)
def test_the_rule_is_the_apprentices(ccnl_id: str) -> None:
    """Both CCNLs pay the apprentices' hours only."""
    ccnl = load_ccnl(ccnl_id)
    rule = _rule(_ctx(ccnl), apprentice=True)  # type: ignore[arg-type]
    assert rule.apprentices_only is True
    with pytest.raises(InvalidInputError, match="of apprentices"):
        _rule(_ctx(ccnl), apprentice=False)  # type: ignore[arg-type]


def test_a_rule_for_every_worker_pays_a_worker_not_apprentice() -> None:
    """A clause not limited to apprentices pays anyone."""
    ccnl = load_ccnl("turismo-federalberghi")
    assert ccnl.work_rules is not None
    rule = ccnl.work_rules.paid_training
    assert rule is not None
    rules = ccnl.work_rules.model_copy(
        update={"paid_training": rule.model_copy(update={"apprentices_only": False})}
    )
    everyone = ccnl.model_copy(update={"work_rules": rules})
    assert _rule(_ctx(everyone), apprentice=False) is rules.paid_training  # type: ignore[arg-type]


@pytest.mark.parametrize("ccnl", [None, "no-rules", "lapidei-industria"])
def test_without_the_clause_the_event_is_refused(ccnl: str | None) -> None:
    """No CCNL, no work rules, or no clause: refused."""
    loaded: object = None
    if ccnl == "no-rules":
        loaded = load_ccnl("lapidei-industria").model_copy(update={"work_rules": None})
    elif ccnl is not None:
        loaded = load_ccnl(ccnl)
    with pytest.raises(InvalidInputError, match="pays no training") as caught:
        _rule(_ctx(loaded), apprentice=True)  # type: ignore[arg-type]
    assert caught.value.field == "TrainingHoursEvent"
