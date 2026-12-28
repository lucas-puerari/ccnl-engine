"""Hours of the year: kinds, stated counts, unknown months and later runs."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.balance.competence.month.models import ClosedMonth, ExtraHours
from ccnl_engine.balance.competence.month.rules import joined_months
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.event.facade import BonusEvent, OvertimeEvent
from ccnl_engine.inputs import EmploymentPeriod
from ccnl_engine.run.models import RunKind
from ccnl_engine.run.types import PeriodId
from ccnl_engine.working_time.inputs import OvertimeKind
from ccnl_engine.working_time.overtime.year.rules import (
    closed_hours,
    counts_the_year,
    event_hours,
    with_year_hours,
)
from ccnl_engine.working_time.overtime.year.services import (
    extra_hour_months,
    year_hours_decisions,
)

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest

_WASTE, _BUILDING = "igiene-ambientale-utilitalia", "edilizia-ance"
_ONE = ExtraHours(Decimal(20), Decimal(12), Decimal(6), Decimal(4))


def _month(
    month: int, hours: ExtraHours | None = _ONE, year: int = 2026
) -> ClosedMonth:
    return ClosedMonth(date(year, month, 1), extra_hours=hours)


def _event(
    hours: int,
    kind: OvertimeKind = OvertimeKind.WEEKDAY,
    on: date = date(2026, 3, 10),
    **stated: Decimal,
) -> OvertimeEvent:
    return OvertimeEvent(on, Decimal(hours), kind=kind, **stated)  # type: ignore[arg-type]


def _request(
    *events: object,
    months: tuple[ClosedMonth, ...] = (),
    hired: date | None = None,
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(2026, 3),
            employment_period=None if hired is None else EmploymentPeriod(hired),
            events=events,
            opening_state=SimpleNamespace(
                accrual=SimpleNamespace(closed_months=months)
            ),
        ),
    )


def _context(
    request: PeriodCalculationRequest,
    slug: str = _WASTE,
    kind: RunKind = RunKind.REGULAR,
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            request=request,
            run_kind=kind,
            opening=request.opening_state,
            contract=SimpleNamespace(
                ccnl=load_ccnl(slug),
                tctx=SimpleNamespace(competence=date(2026, 3, 1)),
            ),
        ),
    )


@pytest.mark.parametrize(
    ("slug", "counts"),
    [
        (_WASTE, True),
        (_BUILDING, True),
        ("metalmeccanico-federmeccanica", True),
        ("commercio-confcommercio", False),
    ],
)
def test_which_ccnls_count_the_hours_of_the_year(slug: str, counts: bool) -> None:
    """A yearly band, a yearly limit, a share of the annual hours; or none."""
    assert counts_the_year(load_ccnl(slug)) is counts


def test_a_ccnl_without_work_rules_counts_nothing() -> None:
    """No work rules, or no time supplements."""
    ccnl = load_ccnl(_WASTE)
    assert not counts_the_year(ccnl.model_copy(update={"work_rules": None}))
    assert ccnl.work_rules is not None
    bare = ccnl.work_rules.model_copy(update={"time_supplements": None})
    assert not counts_the_year(ccnl.model_copy(update={"work_rules": bare}))


def test_the_hours_of_each_kind() -> None:
    """Saturday counts as weekday, a holiday only as overtime; 2025 not at all."""
    events = (
        _event(1),
        _event(2, OvertimeKind.SATURDAY),
        _event(3, OvertimeKind.HOLIDAY),
        _event(4, OvertimeKind.SUPPLEMENTARY),
        _event(5, OvertimeKind.SUPPLEMENTARY_NIGHT),
        _event(6, OvertimeKind.ELASTIC_INCREASE),
        _event(7, OvertimeKind.MULTIWEEK),
        _event(8, on=date(2025, 12, 30)),
        BonusEvent(date(2026, 3, 27), Decimal(9)),
    )
    assert event_hours(events, 2026) == ExtraHours(
        overtime=Decimal(6),
        weekday=Decimal(3),
        supplementary=Decimal(9),
        elastic=Decimal(6),
    )


@pytest.mark.parametrize(
    ("months", "hired", "known"),
    [
        ((_month(1), _month(2)), None, 2),
        ((_month(2),), None, None),
        ((_month(1), _month(2, None)), None, None),
        ((_month(2),), date(2026, 2, 20), 1),
        ((_month(2),), date(2025, 6, 1), None),
        ((_month(1, year=2025), _month(2, year=2025)), None, None),
        ((), date(2026, 3, 9), 0),
    ],
)
def test_the_months_that_make_the_count_known(
    months: tuple[ClosedMonth, ...], hired: date | None, known: int | None
) -> None:
    """Every month of the year since the hire, or nothing."""
    closed = closed_hours(_request(months=months, hired=hired))
    if known is None:
        assert closed is None
    else:
        assert closed == ExtraHours(
            Decimal(20) * known,
            Decimal(12) * known,
            Decimal(6) * known,
            Decimal(4) * known,
        )


def test_each_event_gets_the_counts_its_kind_reads() -> None:
    """Weekday 24 of 40 hours, supplementary 12, elastic 8; bonus untouched."""
    bonus = BonusEvent(date(2026, 3, 27), Decimal(9))
    late = _event(1, on=date(2025, 12, 30))
    events = (
        _event(2),
        _event(3, OvertimeKind.HOLIDAY),
        _event(4, OvertimeKind.SUPPLEMENTARY),
        _event(5, OvertimeKind.SUPPLEMENTARY_NIGHT),
        _event(6, OvertimeKind.ELASTIC_INCREASE),
        _event(7, OvertimeKind.MULTIWEEK),
        bonus,
        late,
    )
    request = _request(*events, months=(_month(1), _month(2)))
    counted = with_year_hours(request, load_ccnl(_WASTE))
    read = [
        (
            e.yearly_overtime_hours_before,
            e.annual_overtime_hours_before,
            e.supplementary_hours_before,
        )
        for e in counted
        if isinstance(e, OvertimeEvent)
    ]
    assert read == [
        (Decimal(24), Decimal(40), None),
        (None, Decimal(42), None),
        (Decimal(12), None, Decimal(12)),
        (Decimal(16), None, Decimal(16)),
        (Decimal(8), None, None),
        (None, None, None),
        (None, None, None),
    ]
    assert counted[6] is bonus
    assert counted[7] is late


def test_a_stated_count_wins_and_the_next_events_go_on_from_it() -> None:
    """100 stated, then 110, also when the earlier months are unknown."""
    stated = _event(10, yearly_overtime_hours_before=Decimal(100))
    for months in ((), (_month(1), _month(2))):
        first, second = with_year_hours(
            _request(stated, _event(5), months=months), load_ccnl(_WASTE)
        )
        assert isinstance(first, OvertimeEvent)
        assert isinstance(second, OvertimeEvent)
        assert first.yearly_overtime_hours_before == Decimal(100)
        assert second.yearly_overtime_hours_before == Decimal(110)
        assert second.annual_overtime_hours_before == (Decimal(50) if months else None)


def test_a_ccnl_that_counts_nothing_keeps_the_events_and_no_month() -> None:
    """Commercio: the same tuple, no month, no decision."""
    request = _request(_event(1), months=(_month(1), _month(2)))
    assert with_year_hours(request, load_ccnl("commercio-confcommercio")) is (
        request.events
    )
    ctx = _context(request, "commercio-confcommercio")
    assert extra_hour_months(ctx) == ()
    assert year_hours_decisions(ctx) == ()


def test_the_months_kept_after_a_run() -> None:
    """The year only, without the facts of other clauses; another run adds."""
    kept = (
        _month(12, year=2025),
        ClosedMonth(date(2026, 1, 1), Decimal(160), Decimal(9), _ONE),
        _month(2, None),
        _month(3),
    )
    request = _request(_event(2), months=kept)
    own = ExtraHours(overtime=Decimal(2), weekday=Decimal(2))
    assert extra_hour_months(_context(_request(_event(2), months=kept[:2]))) == (
        _month(1),
        _month(3, own),
    )
    assert extra_hour_months(_context(request, kind=RunKind.THIRTEENTH)) == (
        _month(1),
        _month(3, ExtraHours(Decimal(22), Decimal(14), Decimal(6), Decimal(4))),
    )


def test_the_decision_names_the_months_and_their_hours() -> None:
    """Only for a run with overtime whose earlier months are all known."""
    months = (_month(1), _month(2))
    (decision,) = year_hours_decisions(_context(_request(_event(1), months=months)))
    assert decision.capability == "overtime"
    assert decision.reason_code == "year_hours_from_closed_months"
    assert decision.rule == f"{_WASTE}:work_rules.time_supplements"
    assert decision.rule_version == "2026"
    assert decision.amount is None
    assert decision.inputs == {
        "first_month": "2026-01",
        "last_month": "2026-02",
        "overtime": Decimal(40),
        "weekday": Decimal(24),
        "supplementary": Decimal(12),
        "elastic": Decimal(8),
    }
    bonus = BonusEvent(date(2026, 3, 27), Decimal(9))
    for request in (
        _request(bonus, months=months),
        _request(_event(1), months=months[1:]),
        _request(_event(1), hired=date(2026, 3, 1)),
    ):
        assert year_hours_decisions(_context(request)) == ()


def test_joined_months_take_each_fact_where_it_is_known() -> None:
    """Hours of one clause, commissions of another, one entry a month."""
    one, two, three = (date(2026, m, 1) for m in (1, 2, 3))
    joined = joined_months(
        (ClosedMonth(two, Decimal(160)), ClosedMonth(three, Decimal(150))),
        (ClosedMonth(one, commissions=Decimal(7)), ClosedMonth(two, Decimal(1))),
        (ClosedMonth(two, commissions=Decimal(8), extra_hours=_ONE),),
    )
    assert joined == (
        ClosedMonth(one, commissions=Decimal(7)),
        ClosedMonth(two, Decimal(160), Decimal(8), _ONE),
        ClosedMonth(three, Decimal(150)),
    )
    assert joined_months((), ()) == ()
