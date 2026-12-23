"""Commercio, agenti immobiliari FIMAA: protocol 4, art. 5 (2026 text, PDF p. 528).

A programme of flexibility may raise the week "sino al limite di 44
(quarantaquattro) ore settimanali" (point 1) or "48 (quarantotto)" (point
2); each such week adds to the paid permits of art. 161 "45 (quarantacinque)
minuti" (point 1) or "70 (settanta) minuti" (point 2), the week paid as the
contractual one.  The hours not taken "saranno pagate con la maggiorazione
prevista per le ore di straordinario" (art. 8: 15%) "entro e non oltre il
sesto mese successivo" to the end of the programme.

January 2026, a level 4 worker of a FIMAA agency, programme from January:
weeks of 44, 48, 49 and 40 hours earn 45 + 70 + 0 + 0 = 115 minutes, 23
twelfths of an hour credited to the flessibilita bucket of 2026.  A week
of 42 hours in a programme of point 2 earns its 70 minutes.  A week
over 48 hours is beyond the regime.

Another Commercio employer grants none in a programme of art. 140 (PDF pp.
174-175).  A second-level agreement may set a longer one, with 45 minutes a
week under art. 141 (up to 48 hours, 16 weeks) and art. 142 point 1 (up to
44, 24 weeks) and 70 under art. 142 point 2 (up to 48, 24 weeks): the hours
alone do not tell which one holds, so the run credits nothing and says it is
incomplete.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.decision.models import CalculationStatus
from ccnl_engine.events import FlexibilityWeekEvent
from ccnl_engine.leave.flexibility.services import flexibility_premiums, payout_month
from ccnl_engine.leave.types import LeaveBucket
from ccnl_engine.working_time.subsector.rules import with_subsector
from tests.knowledge.ccnl_engine.support import EMPLOYER, regular_period

_WEEKS = tuple(
    FlexibilityWeekEvent(date(2026, 1, day), Decimal(hours))
    for day, hours in ((5, 44), (12, 48), (19, 49), (26, 40))
)


def _run(
    subsector: str | None, events: tuple[FlexibilityWeekEvent, ...] = _WEEKS
) -> tuple[list[tuple[str, Decimal]], Decimal]:
    """Return the permit of each week and the twelfths credited.

    Returns:
        The reason and permit hours of each ``leave`` decision, and the
        twelfths of an hour of the ``flessibilita`` bucket.
    """
    result = regular_period(
        employer=replace(EMPLOYER, subsector=subsector, flexibility_programme_month=1),
        events=events,
    )
    weeks = [
        (d.reason_code, Decimal(d.inputs["permit_hours"]))
        for d in result.decisions
        if d.capability == "leave"
    ]
    assert all(
        d.status
        is (CalculationStatus.FINAL if subsector else CalculationStatus.INCOMPLETE)
        for d in result.decisions
        if d.capability == "leave"
    )
    credited = sum(
        (
            Decimal(b.accrued_twelfths)
            for b in result.closing_state.accrual.leave.balances
            if b.bucket is LeaveBucket.FLESSIBILITA
        ),
        Decimal(0),
    )
    return weeks, credited


@pytest.mark.census("commercio-confcommercio")
def test_the_weeks_of_a_fimaa_agency() -> None:
    """45 minutes up to 44 hours, 70 up to 48, none beyond: 23 twelfths."""
    weeks, credited = _run("agenti_immobiliari")

    assert [hours for _, hours in weeks] == [
        Decimal(45) / 60,
        Decimal(70) / 60,
        Decimal(0),
        Decimal(0),
    ]
    assert {reason for reason, _ in weeks} == {"flexibility_week"}
    assert credited.quantize(Decimal(1)) == Decimal(23)


@pytest.mark.census("commercio-confcommercio")
def test_a_short_week_of_the_longer_programme_earns_seventy_minutes() -> None:
    """Point 2 grants 70 minutes "per ciascuna settimana": 14 twelfths, not 9."""
    week = FlexibilityWeekEvent(date(2026, 1, 5), Decimal(42), Decimal(48))
    weeks, credited = _run("agenti_immobiliari", (week,))

    assert weeks == [("flexibility_week", Decimal(70) / 60)]
    assert credited.quantize(Decimal(1)) == Decimal(14)


@pytest.mark.census("commercio-confcommercio")
def test_another_employer_has_no_flexibility_permits() -> None:
    """Arts. 140 to 142 differ by the agreement: no permit is guessed."""
    weeks, credited = _run(None)

    assert {reason for reason, _ in weeks} == {"flexibility_not_modelled"}
    assert credited == Decimal(0)


@pytest.mark.census("commercio-confcommercio")
def test_the_hours_left_are_paid_as_overtime_six_months_later() -> None:
    """15% of art. 8, in the pay of June 2027 for the programme of 2026."""
    ccnl, _ = with_subsector(
        load_ccnl("commercio-confcommercio"), "agenti_immobiliari", None, level_code="4"
    )
    work = ccnl.work_rules
    assert work is not None
    rules = work.leave_rules
    assert rules is not None
    assert rules.flexibility is not None

    assert flexibility_premiums(ccnl, rules, date(2027, 6, 1)) == {
        LeaveBucket.FLESSIBILITA: Decimal("0.15")
    }
    assert payout_month(2026, 1, rules.flexibility.payout_months_after) == (2027, 6)
