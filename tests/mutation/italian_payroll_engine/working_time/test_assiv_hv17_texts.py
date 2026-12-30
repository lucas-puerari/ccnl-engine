"""Vigilanza ASSIV (CNEL HV17): leave, sickness and premiums of the 2013 text.

CCNL 8 April 2013, ADAPT copy (sha256 c6b3a617...): GPG art. 85 (PDF p.
60-61) 25/23/22 days of ferie by rota; servizi fiduciari art. 19 (p. 115) 22
days on five days, 26 on six; art. 10 (p. 111) the daily quota over 22 or 26;
art. 124 (p. 83) the net pay for 180 days with the INPS indemnity included,
which art. 30 of the servizi fiduciari section applies through art. 125; art.
11 (p. 112) the sixth-day 10%; Titolo III (p. 106) the supplementary hours of
part-time at 38%.

March 2026, servizi fiduciari level D: 1262.86 over 173 = 7.29977 an hour.
Sixth day, 8 h x 10% = 5.8398, 5.84; supplementary, 2 h x 1.38 = 20.1474,
20.15.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.rota.inputs import Rota
from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.rota.rules import with_rota
from italian_payroll_engine.working_time.week.rules import with_week_days

_GPG = "vigilanza-privata-assiv"
_SF = "vigilanza-privata-assiv-sf"


@pytest.mark.census("vigilanza-privata-assiv-sf")
@pytest.mark.parametrize(("days", "annual"), [(None, "26"), (5, "22"), (6, "26")])
def test_the_sf_ferie_of_the_week(days: int | None, annual: str) -> None:
    """Art. 19: 22 days on five days, 26 on six or when the week is unstated."""
    ccnl = load_ccnl(_SF)
    if days is not None:
        ccnl = with_week_days(ccnl, days)
    assert ccnl.work_rules is not None
    leave = ccnl.work_rules.leave_rules
    assert leave is not None

    assert leave.annual_days(36, date(2026, 3, 1)) == Decimal(annual)


@pytest.mark.census("vigilanza-privata-assiv-sf")
@pytest.mark.parametrize(
    ("days", "method"),
    [(None, DailyDivisorMethod.BY_26), (5, DailyDivisorMethod.BY_22)],
)
def test_the_sf_daily_quota_of_the_week(
    days: int | None, method: DailyDivisorMethod
) -> None:
    """Art. 10: '22 o 26 per la determinazione della retribuzione giornaliera'."""
    ccnl = load_ccnl(_SF)
    if days is not None:
        ccnl = with_week_days(ccnl, days)
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.absence_rules is not None

    assert ccnl.work_rules.absence_rules.daily_divisor_method is method


@pytest.mark.census("vigilanza-privata-assiv")
@pytest.mark.parametrize(
    ("rota", "annual"),
    [
        (None, "25"),
        (Rota.FIVE_ONE, "25"),
        (Rota.SIX_ONE_ONE, "23"),
        (Rota.FIVE_TWO, "22"),
    ],
)
def test_the_gpg_ferie_of_the_rota(rota: Rota | None, annual: str) -> None:
    """Art. 85: 25 days on 5+1 (the default), 23 on 6+1+1, 22 on 5+2."""
    rules = with_rota(load_ccnl(_GPG), rota).work_rules
    assert rules is not None
    assert rules.leave_rules is not None

    assert rules.leave_rules.default_annual_days == Decimal(annual)


@pytest.mark.parametrize("slug", [_GPG, _SF])
def test_the_sickness_pays_the_full_net_pay_for_180_days(slug: str) -> None:
    """Art. 124: 100% from day 1, net basis; 240 days of comporto in the year."""
    rules = load_ccnl(slug).work_rules
    assert rules is not None
    sickness = rules.sickness_rules
    assert sickness is not None

    assert (
        sickness.carenza_integration_rate,
        sickness.full_pay_integration_rate,
        sickness.net_basis,
        sickness.max_duration_days,
        sickness.comporto_calendar_year,
        [(t.month_from, t.integration_rate) for t in sickness.tiers],
    ) == (Decimal(1), Decimal(1), True, 240, True, [(7, Decimal(0))])


def test_the_gpg_apprenticeship_is_a_declared_residual() -> None:
    """The missing 2013 annex leaves the 2004 ladder an assumed reading."""
    tracks = load_ccnl(_GPG).apprenticeship
    assert len(tracks) == 4
    assert all(
        t.provenance is not None and t.provenance.status.value == "assumed"
        for t in tracks
    )
    assert {level for t in tracks for level in t.destination_levels} == {
        "2",
        "3",
        "4",
        "5",
        "6",
    }


def _run(events: tuple[object, ...]) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=_SF,
            level_code="D",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=events,  # type: ignore[arg-type]
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


@pytest.mark.census("vigilanza-privata-assiv-sf")
def test_the_sixth_day_premium() -> None:
    """Art. 11: 'INDENNITA' SESTO GIORNO DIURNO/NOTTURNO 10%', 8 h x 0.73 = 5.84."""
    event = HolidayWorkEvent(
        date(2026, 3, 14), hours=Decimal(8), kind=HolidayWorkKind.SATURDAY_SIXTH_DAY
    )
    (decision,) = (
        d
        for d in _run((event,)).decisions
        if d.reason_code == "ccnl_supplement_applied"
    )

    assert (decision.inputs["band_code"], decision.amount) == (
        "SF_SESTO_GIORNO",
        Decimal("5.84"),
    )


@pytest.mark.census("vigilanza-privata-assiv-sf")
def test_the_supplementary_hours_of_part_time() -> None:
    """Titolo III: 'LAVORO SUPPLEMENTARE DIURNO 38% forfettizzato'."""
    event = OvertimeEvent(
        date(2026, 3, 12), hours=Decimal(2), kind=OvertimeKind.SUPPLEMENTARY
    )
    (decision,) = (
        d
        for d in _run((event,)).decisions
        if d.reason_code == "ccnl_overtime_band_applied"
    )

    assert decision.inputs["multiplier"] == Decimal("1.38")
    assert decision.amount == Decimal("20.15")


@pytest.mark.parametrize(
    ("slug", "days", "divisor"),
    [(_GPG, None, "26"), (_SF, None, "26"), (_SF, 6, "26"), (_SF, 5, "22")],
)
def test_the_ferie_accrue_and_settle(slug: str, days: int | None, divisor: str) -> None:
    """Art. 87: a twelfth a month, fractions over 15 days count.

    The ferie left are paid at the daily quota (art. 115 over 26; SF art. 10,
    22 on a five-day week); no permit buckets.
    """
    ccnl = load_ccnl(slug)
    if days is not None:
        ccnl = with_week_days(ccnl, days)
    assert ccnl.work_rules is not None
    leave = ccnl.work_rules.leave_rules
    assert leave is not None
    assert leave.ferie_accrual is not None
    assert leave.termination is not None

    assert (
        leave.ferie_accrual.month_credit,
        leave.termination.ferie_divisor,
        leave.termination.permits_hourly,
    ) == ("more_than_half", Decimal(divisor), False)
