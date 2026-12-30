"""The sick days that stop a part of the leave, by the clause and the category."""

from __future__ import annotations

from datetime import date, timedelta
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.leave.accrual.sickness import services
from italian_payroll_engine.leave.accrual.sickness.services import LeaveCut, leave_cut
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext

_CCNL = load_ccnl("informatica-pmi-unimatica")
_WORK = present(_CCNL.work_rules)
_RULES = present(_WORK.sickness_rules)
_COUNT = present(_RULES.cumulation)
_CLAUSE = present(_COUNT.leave_past_comporto)
_ILL = SicknessEpisode(
    "long",
    date(2025, 7, 1),
    date(2027, 9, 30),
    hospital_stays=(),
    serious_illness=False,
    excluded_comporto_days=(),
)
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


def _with(**clause: object) -> CCNL:
    count = _COUNT.model_copy(
        update={"leave_past_comporto": _CLAUSE.model_copy(update=clause)}
    )
    rules = _RULES.model_copy(update={"cumulation": count})
    work = _WORK.model_copy(update={"sickness_rules": rules})
    return _CCNL.model_copy(update={"work_rules": work})


def _cut(
    monkeypatch: pytest.MonkeyPatch,
    category: WorkerCategory | None,
    *,
    year: int = 2026,
    month: int = 10,
    disabled: bool = False,
    ccnl: CCNL = _CCNL,
    recorded: bool = False,
) -> LeaveCut:
    monkeypatch.setattr(
        services, "worker_of", lambda _: SicknessWorker(disabled=disabled)
    )
    ctx = SimpleNamespace(
        contract=SimpleNamespace(ccnl=ccnl),
        request=SimpleNamespace(
            events=() if recorded else (_ILL,), period_id=PeriodId(year, month)
        ),
        opening=SimpleNamespace(
            accrual=SimpleNamespace(sickness_episodes=(_ILL,) if recorded else ())
        ),
        worker_category=category,
    )
    return leave_cut(cast("RunContext", ctx))


def _month(year: int, month: int, first: int, last: int) -> frozenset[date]:
    start = date(year, month, first)
    return frozenset(start + timedelta(days=n) for n in range(last - first + 1))


_OCTOBER = _month(2026, 10, 1, 31)


@pytest.mark.parametrize("recorded", [True, False])
def test_an_operaio_matures_the_legal_ferie_alone(
    monkeypatch: pytest.MonkeyPatch, recorded: bool
) -> None:
    """The days of the month alone, of the same year; the permits go on."""
    found = _cut(monkeypatch, _OPERAIO, recorded=recorded)
    september = _cut(monkeypatch, _OPERAIO, month=9, recorded=recorded)
    next_year = _cut(monkeypatch, _OPERAIO, year=2027, month=9, recorded=recorded)

    assert found == LeaveCut(ferie=_OCTOBER)
    assert september == LeaveCut(ferie=_month(2026, 9, 29, 30))
    assert next_year == LeaveCut(ferie=_month(2027, 9, 1, 30))


@pytest.mark.parametrize("category", [_OPERAIO, _IMPIEGATO, None])
def test_the_days_of_a_disability_stop_both(
    monkeypatch: pytest.MonkeyPatch, category: WorkerCategory | None
) -> None:
    """Whatever the category, which then changes nothing."""
    found = _cut(monkeypatch, category, disabled=True)

    assert found == LeaveCut(ferie=_OCTOBER, permits=_OCTOBER, known=True)


def test_past_the_days_of_a_disability(monkeypatch: pytest.MonkeyPatch) -> None:
    """To 27 December for the permits; an operaio has no ferie above to the end."""
    added = _month(2026, 12, 1, 27)
    operaio = _cut(monkeypatch, _OPERAIO, month=12, disabled=True)
    impiegato = _cut(monkeypatch, _IMPIEGATO, month=12, disabled=True)
    unknown = _cut(monkeypatch, None, month=12, disabled=True)

    assert operaio == LeaveCut(ferie=_month(2026, 12, 1, 31), permits=added)
    assert impiegato == LeaveCut(ferie=added, permits=added)
    assert unknown == LeaveCut(ferie=added, permits=added, known=False)


def test_an_impiegato_and_a_category_not_stated(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Nothing stops; without the category the accrual is not known."""
    assert _cut(monkeypatch, _IMPIEGATO) == LeaveCut()
    assert _cut(monkeypatch, None) == LeaveCut(known=False)
    assert _cut(monkeypatch, None, month=8) == LeaveCut()


def test_each_part_of_the_clause_stands_alone(monkeypatch: pytest.MonkeyPatch) -> None:
    """A clause without categories, and one without the disability."""
    no_category = _with(ferie_categories=frozenset())
    no_disability = _with(disability_days=False)

    assert _cut(monkeypatch, None, ccnl=no_category) == LeaveCut()
    assert _cut(monkeypatch, _OPERAIO, ccnl=no_disability, disabled=True) == LeaveCut(
        ferie=_OCTOBER
    )
    assert (
        _cut(monkeypatch, _IMPIEGATO, ccnl=no_disability, disabled=True) == LeaveCut()
    )


@pytest.mark.parametrize("category", [_OPERAIO, _IMPIEGATO])
def test_the_permits_stop_on_every_day_past_the_comporto(
    monkeypatch: pytest.MonkeyPatch, category: WorkerCategory
) -> None:
    """Where the clause says so, disability or not; the ferie by the category."""
    clause = _with(permits=True)
    ferie = _OCTOBER if category is _OPERAIO else frozenset[date]()

    assert _cut(monkeypatch, category, ccnl=clause) == LeaveCut(
        ferie=ferie, permits=_OCTOBER
    )


@pytest.mark.parametrize("category", [_OPERAIO, _IMPIEGATO])
def test_a_day_of_ferie_is_a_fifth_of_the_week(
    monkeypatch: pytest.MonkeyPatch, category: WorkerCategory
) -> None:
    """Where the clause says so, whatever the category."""
    assert _cut(monkeypatch, category).fifths is False
    assert _cut(monkeypatch, category, ccnl=_with(ferie_in_fifths=True)).fifths is True


def test_a_ccnl_without_the_clause_stops_nothing() -> None:
    """No work rules, sickness rules, count or clause; no fact is read."""
    count = _COUNT.model_copy(update={"leave_past_comporto": None})
    sickness = (
        None,
        _RULES.model_copy(update={"cumulation": None}),
        _RULES.model_copy(update={"cumulation": count}),
    )
    works = [_WORK.model_copy(update={"sickness_rules": rules}) for rules in sickness]
    for work in (None, *works):
        ccnl = _CCNL.model_copy(update={"work_rules": work})
        ctx = SimpleNamespace(contract=SimpleNamespace(ccnl=ccnl))

        assert leave_cut(cast("RunContext", ctx)) == LeaveCut()
