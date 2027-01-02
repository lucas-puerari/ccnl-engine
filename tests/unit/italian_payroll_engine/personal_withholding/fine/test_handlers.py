"""Disciplinary fine caps and their reported calculation inputs."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import patch

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.personal_withholding.fine import handlers
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.models import Allowance
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.provenance.source.models import SourceLocation


_DAY = date(2026, 1, 15)


def test_monthly_cap_includes_cash_allowances() -> None:
    """Five thirtieths of (2400 + 300 + 300) is 500."""
    allowance = cast("Allowance", SimpleNamespace(in_kind=False))
    chain = MonthlyPayChain(
        base=Decimal(2400),
        seniority=Decimal(300),
        allowances=((allowance, Decimal(300)),),
    )
    terms = HourlyTerms(
        ccnl=load_ccnl("forze-polizia-ordinamento-civile"),
        level_code="AGENTE",
        month_chain=chain,
    )
    ctx = cast("_EventHandlerCtx", SimpleNamespace(hourly=terms))
    limit = handlers._monthly_limit(DisciplinaryFineEvent(_DAY, Decimal(600)), ctx)
    assert limit is not None
    assert limit.amount == Decimal(500)
    assert limit.inputs == {
        "fixed_monthly_pay": Decimal(3000),
        "cap_thirtieths": Decimal(5),
        "cap": Decimal(500),
    }


def test_derived_cap_reports_hours_and_divisor(monkeypatch: pytest.MonkeyPatch) -> None:
    """A derived four-hour ceiling reports its hours, cap and divisor."""
    source = cast("SourceLocation", SimpleNamespace(section="Art. 1"))
    monkeypatch.setattr(
        handlers,
        "derived_fine_cap",
        lambda *_: (Decimal(40), Decimal(156), source, "36 * 52 / 12"),
    )
    ctx = cast("_EventHandlerCtx", SimpleNamespace(hourly=HourlyTerms()))
    limit = handlers._limit(DisciplinaryFineEvent(_DAY, Decimal(100)), ctx)
    assert limit.inputs == {
        "cap_hours": Decimal(4),
        "cap": Decimal(40),
        "derived_divisor": Decimal(156),
    }
    (issue,) = limit.issues
    assert issue.message.endswith("this is not an overtime or premium hourly base")


def test_hourly_base_request_identifies_fine_field_and_capability() -> None:
    """The hourly-base request identifies the caller for any derivation error."""
    terms = HourlyTerms()
    ctx = cast("_EventHandlerCtx", SimpleNamespace(hourly=terms))
    with patch.object(
        HourlyTerms, "base", return_value=SimpleNamespace(rate=Decimal(10))
    ) as base:
        limit = handlers._limit(DisciplinaryFineEvent(_DAY, Decimal(100)), ctx)

    assert limit.amount == Decimal(40)  # Four hours at 10 per hour.
    base.assert_called_once_with(
        _DAY, "DisciplinaryFineEvent.amount", "disciplinary_fine"
    )


def test_missing_monthly_pay_explains_unchecked_cap() -> None:
    """The notice identifies the fixed monthly pay missing from the cap."""
    terms = HourlyTerms(
        ccnl=load_ccnl("forze-polizia-ordinamento-civile"), level_code="AGENTE"
    )
    ctx = cast("_EventHandlerCtx", SimpleNamespace(hourly=terms))
    limit = handlers._monthly_limit(DisciplinaryFineEvent(_DAY, Decimal(600)), ctx)
    assert limit is not None
    (issue,) = limit.issues
    assert issue.message == (
        "Fixed monthly pay is unavailable for the special disciplinary fine cap."
    )


def _range(**changes: object) -> _EventHandlerCtx:
    """Return the context of a health manager fined from 200 to 500 euro.

    Returns:
        The context, without a monthly pay or an hourly base.
    """
    ccnl = load_ccnl("dirigenza-sanitaria-area-sanita-aran")
    work = ccnl.work_rules
    assert work is not None
    cap = work.fine_caps[0].model_copy(update=changes)
    ccnl = ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"fine_caps": (cap,)})}
    )
    terms = HourlyTerms(ccnl=ccnl, level_code="DIRIGENTE")
    return cast("_EventHandlerCtx", SimpleNamespace(hourly=terms))


@pytest.mark.parametrize(
    ("fine", "notices"),
    [
        ("199.99", ["disciplinary_fine_below_minimum"]),
        ("200", []),
        ("500", []),
        ("500.01", ["disciplinary_fine_above_cap"]),
    ],
)
def test_a_range_in_euro_replaces_the_four_hours(fine: str, notices: list[str]) -> None:
    """The fine is withheld up to 500; the clause is the source of the cap."""
    event = DisciplinaryFineEvent(_DAY, Decimal(fine))
    effect = handlers._handle_disciplinary_fine(event, _range())

    (decision,) = effect.decisions
    assert decision.amount == min(Decimal(fine), Decimal(500))
    assert decision.inputs["cap"] == Decimal(500)
    assert decision.inputs["minimum"] == Decimal(200)
    assert decision.source is not None
    assert decision.source.section == "Art. 49 c. 4"
    assert [issue.code for issue in effect.issues] == notices


def test_the_notices_of_a_range_state_its_limits() -> None:
    """Under the minimum the fine is withheld as stated, over it the rest is not."""
    low = handlers._handle_disciplinary_fine(
        DisciplinaryFineEvent(_DAY, Decimal(150)), _range()
    )
    high = handlers._handle_disciplinary_fine(
        DisciplinaryFineEvent(_DAY, Decimal(600)), _range()
    )

    assert [i.message for i in low.issues] == [
        "the CCNL sets the fine from 200 to 500: the fine of 150 is withheld as stated"
    ]
    (issue,) = high.issues
    assert issue.message == (
        "the fine of 600 exceeds the maximum fine of the CCNL, 500: 500 is "
        "withheld and 100 is not"
    )


def test_a_maximum_alone_asks_for_no_minimum() -> None:
    """Without a minimum a small fine has no notice and the decision no input."""
    event = DisciplinaryFineEvent(_DAY, Decimal(1))
    effect = handlers._handle_disciplinary_fine(event, _range(minimum_amount=None))

    assert effect.issues == []
    assert "minimum" not in effect.decisions[0].inputs


def test_no_amount_leaves_the_other_caps() -> None:
    """A cap in hours, or no cap at all, is no range in euro."""
    event = DisciplinaryFineEvent(_DAY, Decimal(1))
    hours = _range(amount=None, minimum_amount=None, hours=Decimal(3))
    none = cast("_EventHandlerCtx", SimpleNamespace(hourly=HourlyTerms()))

    assert handlers._amount_limit(event, hours) is None
    assert handlers._amount_limit(event, none) is None


def _paid(ccnl_id: str, level: str) -> _EventHandlerCtx:
    """Return the context of a worker of the level paid 1,560 a month.

    Returns:
        The context, without the hourly base the agreement does not give.
    """
    chain = MonthlyPayChain(base=Decimal(1560), seniority=Decimal(0), allowances=())
    ccnl = load_ccnl(ccnl_id)
    terms = HourlyTerms(ccnl=ccnl, level_code=level, chain=chain)
    return cast("_EventHandlerCtx", SimpleNamespace(hourly=terms))


def test_a_fine_over_the_hours_of_the_week_is_cut_to_the_cap_of_the_clause() -> None:
    """Enti di ricerca: 1,560 / (36 x 52 / 12) = 10 an hour, four are 40."""
    ccnl = load_ccnl("enti-ricerca-aran")
    assert ccnl.work_rules is not None
    clause = ccnl.work_rules.fine_caps[0]
    effect = handlers._handle_disciplinary_fine(
        DisciplinaryFineEvent(_DAY, Decimal(100)),
        _paid("enti-ricerca-aran", clause.levels[0]),
    )

    (decision,) = effect.decisions
    assert decision.amount == Decimal(40)
    assert decision.source == clause.provenance.location
    (above,) = (i for i in effect.issues if i.code == "disciplinary_fine_above_cap")
    assert decision.source is not None
    assert str(decision.source.section) in above.message


def test_a_police_fine_over_the_cap_says_how_it_is_measured() -> None:
    """Five thirtieths of 1,560 are 260: 300 are cut, and the notice says why."""
    effect = handlers._handle_disciplinary_fine(
        DisciplinaryFineEvent(_DAY, Decimal(300)),
        _paid("forze-polizia-ordinamento-civile", "AGENTE"),
    )

    assert effect.decisions[0].amount == Decimal(260)
    (above,) = effect.issues
    assert "5 thirtieths" in above.message
