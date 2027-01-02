"""What the average shift premium is measured on, and the holidays it is paid for."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.events import (
    AbsenceEvent,
    GenderViolenceLeaveEvent,
    HolidayWorkEvent,
    HolidayWorkKind,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.variable_pay.shift_average.rules import (
    SHIFT_AVERAGE,
    extra_month_average,
    monthly_average,
    with_days_off,
)

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_CHIMICA = load_ccnl("chimica-farmaceutica-federchimica")
_END = date(2026, 12, 31)
_DAYS = frozenset({date(2026, 12, 8), date(2026, 12, 25), date(2026, 12, 26)})
_WHOLE = Decimal(1)
_WORKED = HolidayWorkKind.HOLIDAY_COMPENSATORY_REST


def shift_allowance(code: str, *, in_kind: bool = False) -> Allowance:
    """Return an allowance of ``code``.

    Returns:
        One paid every month.
    """
    period = ValidityPeriod(valid_from=date.min, valid_until=None, value=Decimal(1))
    return Allowance(
        code=code,
        description=code,
        monthly=TimeSeries(periods=(period,)),
        in_kind=in_kind,
    )


_CHAIN = MonthlyPayChain(
    base=Decimal(1000),
    seniority=Decimal(100),
    allowances=(
        (shift_allowance("SUPERMINIMO"), Decimal(10)),
        (shift_allowance("EAR"), Decimal(500)),
        (shift_allowance("CANTEEN", in_kind=True), Decimal(700)),
    ),
)


def shift_request(
    *roles: str,
    sector: str | None = None,
    events: tuple[object, ...] = (),
    period: EmploymentPeriod | None = None,
    patron: str | None = None,
    months: int | None = None,
    share: str | None = None,
) -> PeriodCalculationRequest:
    """Return the facts of a request the shift average reads.

    Returns:
        A stand-in for the request; ``months`` on shifts of either extra month,
        ``share`` of the year of the ferie on them.
    """
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            held_roles=frozenset(roles),
            roles=frozenset(roles),
            employer=SimpleNamespace(subsector=sector, patron_saint_day=patron),
            events=events,
            thirteenth_shift_months=months,
            fourteenth_shift_months=months,
            ferie_shift_share=None if share is None else Decimal(share),
            employment_period=period,
            weekly_hours=None,
            full_time_weekly_hours=None,
        ),
    )


@pytest.mark.parametrize(
    ("sector", "roles", "average"),
    [
        (None, ("turno_3x7",), "199.80"),
        ("chimica", ("turno_3x7",), "199.80"),
        ("fibre", ("turno_semicontinuo",), "155.40"),
        (None, ("due_turni", "turno_semicontinuo"), "155.40"),
        (None, ("turno_2x7", "caposquadra"), "44.40"),
        (None, ("caposquadra",), "0"),
        ("abrasivi", ("turno_3x7",), "166.50"),
        ("abrasivi", ("turno_2x7",), "15.000"),
        ("abrasivi", ("due_turni",), "15.000"),
        ("lubrificanti", ("turno_3x7",), "0"),
    ],
)
def test_the_base_of_the_average(
    sector: str | None, roles: tuple[str, ...], average: str
) -> None:
    """1,110 without the EAR and the canteen; 1,000 for the 1.5%."""
    found = monthly_average(_CHAIN, _CHIMICA, shift_request(*roles, sector=sector))

    assert found == Decimal(average)


def test_an_agreement_without_the_clause_has_none() -> None:
    """No work rules at all, and rules without the clause."""
    bare = _CHIMICA.model_copy(update={"work_rules": None})
    request = shift_request("turno_3x7")

    assert monthly_average(_CHAIN, bare, request) == 0
    assert monthly_average(_CHAIN, load_ccnl("commercio-confcommercio"), request) == 0
    assert extra_month_average(_CHAIN, bare, request, "thirteenth", _WHOLE) is _CHAIN


@pytest.mark.parametrize(
    ("kind", "sector", "role", "amount"),
    [
        ("thirteenth", None, "turno_3x7", "199.80"),
        ("thirteenth", "abrasivi", "turno_3x7", "166.50"),
        ("thirteenth", "abrasivi", "due_turni", None),
        ("fourteenth", None, "turno_3x7", None),
        ("regular", None, "turno_3x7", None),
    ],
)
def test_the_tredicesima_alone(
    kind: str, sector: str | None, role: str, amount: str | None
) -> None:
    """The average is a last element of the chain of the tredicesima."""
    request = shift_request(role, sector=sector)
    chain = extra_month_average(_CHAIN, _CHIMICA, request, kind, _WHOLE)

    if amount is None:
        assert chain is _CHAIN
        return
    element, paid = chain.allowances[-1]
    assert (element.code, paid) == (SHIFT_AVERAGE, Decimal(amount))
    assert SHIFT_AVERAGE == "shift_average"
    assert element.description == "average shift premium (istituti contrattuali)"


@pytest.mark.parametrize(
    ("months", "fraction", "amount"),
    [
        (None, "0.5", "199.80"),
        (12, "1", "199.80"),
        (6, "1", "99.90"),
        (3, "0.5", "99.90"),
        (6, "0.5", "199.80"),
        (9, "0.5", "199.80"),
        (1, "1", "16.65"),
        (None, "0", "199.80"),
    ],
)
def test_the_months_on_shifts(months: int | None, fraction: str, amount: str) -> None:
    """What the run pays the fraction of: 16.65 for each month over it."""
    request = shift_request("turno_3x7", months=months)
    chain = extra_month_average(
        _CHAIN, _CHIMICA, request, "thirteenth", Decimal(fraction)
    )

    assert chain.allowances[-1][1] == Decimal(amount)


def test_no_month_on_shifts_adds_nothing() -> None:
    """Zero of a matured tredicesima, and of one of which nothing matured."""
    request = shift_request("turno_3x7", months=0)

    for fraction in (Decimal(1), Decimal(0)):
        chain = extra_month_average(_CHAIN, _CHIMICA, request, "thirteenth", fraction)
        assert (chain == _CHAIN) is (fraction > 0)


def _off(request: PeriodCalculationRequest) -> Decimal:
    chain = with_days_off(_CHAIN, _CHIMICA, request, _END, _CHAIN, _DAYS)
    return sum(
        (paid for element, paid in chain.allowances if element.code == SHIFT_AVERAGE),
        Decimal(0),
    )


_TWO = Decimal("18.27")
_ONE = Decimal("9.13")
_EIGHTH = date(2026, 12, 8)


@pytest.mark.parametrize(
    ("events", "paid"),
    [
        pytest.param((), _TWO, id="none"),
        pytest.param(
            (HolidayWorkEvent(_EIGHTH, None, Decimal(8), _WORKED),), _ONE, id="worked"
        ),
        pytest.param(
            (AbsenceEvent(_EIGHTH, Decimal(8), end_date=_EIGHTH),), _ONE, id="unpaid"
        ),
        pytest.param((GenderViolenceLeaveEvent(days=(_EIGHTH,)),), _ONE, id="violence"),
        pytest.param(
            (SicknessEpisode("s", date(2026, 12, 1), _EIGHTH),), _ONE, id="last-day"
        ),
        pytest.param((SicknessEpisode("s", _EIGHTH, _EIGHTH),), _ONE, id="one-day"),
        pytest.param(
            (SicknessEpisode("s", date(2026, 12, 1), date(2026, 12, 7)),),
            _TWO,
            id="day-before",
        ),
        pytest.param((WorkInjuryEvent(_EIGHTH, _END),), Decimal(0), id="injury"),
        pytest.param((MaternityLeaveEvent(_EIGHTH, _END),), Decimal(0), id="maternity"),
        pytest.param(
            (LeaveTakenEvent(_EIGHTH, LeaveBucket.ROL, Decimal(8)),), _TWO, id="permit"
        ),
        pytest.param(
            (LeaveTakenEvent(_EIGHTH, LeaveBucket.FERIE, Decimal(2)),),
            Decimal("36.53"),
            id="ferie",
        ),
    ],
)
def test_the_holidays_no_event_holds(events: tuple[object, ...], paid: Decimal) -> None:
    """199.80 / 21.875 = 9.1337 for 8 and for 25 December, not the Saturday."""
    assert _off(shift_request("turno_3x7", events=events)) == paid


@pytest.mark.parametrize(
    ("patron", "paid"),
    [
        ("12-14", "27.40"),
        ("12-08", "18.27"),
        ("12-13", "18.27"),
        ("11-16", "18.27"),
        ("02-29", "18.27"),
    ],
    ids=["monday", "a-holiday", "sunday", "another-month", "no-such-day"],
)
def test_the_patron_saint_day(patron: str, paid: str) -> None:
    """A third holiday when it is another working day of the month."""
    assert _off(shift_request("turno_3x7", patron=patron)) == Decimal(paid)


@pytest.mark.parametrize(
    ("first", "last", "paid"),
    [
        (date(2026, 12, 8), None, "18.27"),
        (date(2026, 12, 9), None, "9.13"),
        (date(2025, 1, 1), date(2026, 12, 25), "18.27"),
        (date(2025, 1, 1), date(2026, 12, 24), "9.13"),
    ],
)
def test_the_holidays_of_the_employment(
    first: date, last: date | None, paid: str
) -> None:
    """The day of the hire and that of the end are both in it."""
    period = cast("EmploymentPeriod", SimpleNamespace(started_on=first, ended_on=last))

    assert _off(shift_request("turno_3x7", period=period)) == Decimal(paid)


def test_without_a_role_the_chain_is_the_same() -> None:
    """No element of zero."""
    chain = with_days_off(_CHAIN, _CHIMICA, shift_request(), _END, _CHAIN, _DAYS)

    assert chain is _CHAIN
