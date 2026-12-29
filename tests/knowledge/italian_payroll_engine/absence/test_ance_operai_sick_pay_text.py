"""Edilizia ANCE operai: the pay of an illness and of an injury at work.

Testo coordinato signed on 24 March 2026 (sha256
22363708bbe4eec342bc220466f25fdb58a62564d52349e5f8addc05ffd55f08), PDF pages.
The hour is minimo, ex contingenza and indennità territoriale: 11.397225 at
level 3 over 173, 8.275721 at the row b) over 208 (March 2026).

Art. 26 (pp. 31-32), ill from Monday 2 to Wednesday 11 March 2026, ten days, six
days a week.  A sixth of the week is 6.666667 hours at level 3, 75.9815 a day;
8 hours at the row b), whose week is of 48 (art. 6, p. 12), 66.2058 a day.

- days 1 to 3, an illness over 6 days: 0.5495 x 3 = 1.6485: 125.26 and 109.14;
- days 4 to 10, INPS days but Sunday 8: 0.3795 x 6 = 2.277: 173.01 and 150.75;
- eight hours of unjustified absence in February take off 8/173, 119.46 and
  165.01, or 8/208 for the discontinui, 104.94 and 144.95.

Art. 27 (pp. 32-33), injured on Monday 9 March, unable until the 29th: twenty
calendar days at 0.2538, a seventh of the week each: 11.397225 x 40 / 7 x
5.076 = 330.58, 8.275721 x 48 / 7 x 5.076 = 288.05.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-ance")


def _paid(level: str, event: SicknessEpisode | WorkInjuryEvent) -> dict[str, Decimal]:
    result = building_payslip(
        f"edilizia-ance {level} operaio", hours=100, events=(event,)
    )
    return {i.item_id.split("_evt0_")[-1]: i.amount for i in result.pay_items}


@pytest.mark.parametrize(
    ("level", "absent", "waiting", "later"),
    [
        ("3", None, "125.26", "173.01"),
        ("D1", None, "109.14", "150.75"),
        ("3", 8, "119.46", "165.01"),
        ("D1", 8, "104.94", "144.95"),
    ],
    ids=["level_3", "row_b", "level_3_absent", "row_b_absent"],
)
def test_the_illness(level: str, absent: int | None, waiting: str, later: str) -> None:
    """Art. 26: the coefficients on a sixth of the week, less the absence."""
    paid = _paid(
        level,
        SicknessEpisode(
            episode_id="e1",
            started_on=date(2026, 3, 2),
            ended_on=date(2026, 3, 11),
            inps_base=InpsSicknessBase(Decimal(2000), Decimal(0), paid_days=26),
            unjustified_absence_hours_before=(
                None if absent is None else Decimal(absent)
            ),
        ),
    )
    assert (paid["crnz"], paid["intg"]) == (Decimal(waiting), Decimal(later))


@pytest.mark.parametrize(
    ("level", "pay"), [("3", "330.58"), ("D1", "288.05")], ids=["level_3", "row_b"]
)
def test_the_injury(level: str, pay: str) -> None:
    """Art. 27: 0.2538 of a seventh of the week, each calendar day."""
    event = WorkInjuryEvent(
        injury_on=date(2026, 3, 9),
        ended_on=date(2026, 3, 29),
        inail_ferie_pay=Decimal(0),
    )
    assert _paid(level, event)["intg"] == Decimal(pay)


@pytest.mark.parametrize(
    ("level", "pay"), [("3", "315.30"), ("D1", "276.97")], ids=["level_3", "row_b"]
)
def test_the_injury_after_eight_hours_of_unjustified_absence(
    level: str, pay: str
) -> None:
    """Art. 27: 330.5766 less 8/173; 288.0518 less 8/208 for the row b)."""
    event = WorkInjuryEvent(
        injury_on=date(2026, 3, 9),
        ended_on=date(2026, 3, 29),
        inail_ferie_pay=Decimal(0),
        unjustified_absence_hours_before=Decimal(8),
    )
    assert _paid(level, event)["intg"] == Decimal(pay)


@pytest.mark.parametrize(
    ("checked_until", "waiting", "accrued"),
    [
        # 28 hours x 11.3972 = 319.12; x 18.5% = 59.04
        (None, "0", "59.04"),
        # days 1 and 2 are kept: 2 x 40/6 x 1.0495 x 11.3972; 44 hours, 501.48
        (date(2026, 3, 3), "159.49", "92.77"),
    ],
    ids=["never_checked", "checked_on_day_2"],
)
def test_a_missed_medical_check(
    checked_until: date | None, waiting: str, accrued: str
) -> None:
    """Art. 98: ill 2-20 March, nothing to the 11th and half after it.

    Eight payable days from the 12th, 0.3795 x 40/6 x 11.3972 x 8 = 230.68, half
    115.34; the 18.5% on seven working days of eight hours, half of them.
    """
    paid = _paid(
        "3",
        SicknessEpisode(
            episode_id="march",
            started_on=date(2026, 3, 2),
            ended_on=date(2026, 3, 20),
            inps_base=InpsSicknessBase(Decimal(2000), Decimal(0), paid_days=26),
            missed_check_on=date(2026, 3, 5),
            checked_until=checked_until,
        ),
    )
    assert paid.get("crnz", Decimal(0)) == Decimal(waiting)
    assert paid["intg"] == Decimal("115.34")
    assert paid["cassa_edile_sickness0"] == Decimal(accrued)


def _on_trial(
    event: SicknessEpisode | WorkInjuryEvent, until: date | None
) -> dict[str, Decimal]:
    """Return the month at level 3 of a worker on trial ``until`` a day.

    Returns:
        The amounts by line.
    """
    result = building_payslip(
        "edilizia-ance 3 operaio", hours=80, probation=until, events=(event,)
    )
    return {i.item_id.split("_evt0_")[-1]: i.amount for i in result.pay_items}


def _percentages(paid: dict[str, Decimal]) -> dict[str, Decimal]:
    """Return the 4.95% and the 18.5% the absence adds to those of the hours.

    Returns:
        The amounts by line, without the accruals and the contributions.
    """
    return {
        code: amount
        for code, amount in paid.items()
        if code.startswith(("riposi_annui_", "cassa_edile_"))
        and not code.endswith(("-regular", "_accrual", "_er", "_emp"))
    }


_ILLNESS = SicknessEpisode(
    episode_id="march",
    started_on=date(2026, 3, 2),
    ended_on=date(2026, 3, 11),
    inps_base=InpsSicknessBase(Decimal(2000), Decimal(0), paid_days=26),
)


@pytest.mark.parametrize(
    ("probation", "pay"),
    [
        (date(2026, 3, 31), ["0", "0"]),
        (date(2026, 3, 5), ["0", "144.17"]),
        (date(2026, 3, 1), ["125.26", "173.01"]),
    ],
    ids=["whole", "ends_in_the_illness", "over"],
)
def test_an_illness_in_the_probation_is_not_paid(
    probation: date, pay: list[str]
) -> None:
    """Art. 26: "all'operaio e all'apprendista non in prova"."""
    paid = _on_trial(_ILLNESS, probation)
    assert [paid.get(k, Decimal(0)) for k in ("crnz", "intg")] == [
        Decimal(v) for v in pay
    ]


def test_the_percentages_of_an_illness_in_the_probation() -> None:
    """Art. 26: the 18.5% runs with the job kept, of who is out of the probation."""
    assert _percentages(_on_trial(_ILLNESS, date(2026, 3, 31))) == {}
    assert _percentages(_on_trial(_ILLNESS, None))


def test_an_injury_in_the_probation_keeps_the_percentage_alone() -> None:
    """Art. 27 (p. 33): no coefficient; the percentage of Art. 18, if confirmed."""
    injury = WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 29))
    after, on_trial = (_on_trial(injury, day) for day in (None, date(2026, 3, 31)))
    assert after["intg"] == Decimal("330.58")
    assert "intg" not in on_trial
    assert _percentages(on_trial) == _percentages(after)
    assert _percentages(on_trial)["cassa_edile_injury0"] > 0


@pytest.mark.parametrize(
    ("started", "before", "pay"),
    [
        (date(2025, 6, 19), 0, "56.07"),
        (date(2025, 9, 27), 100, "56.07"),
        (date(2025, 6, 19), None, "115.89"),
        (date(2025, 9, 27), 270, None),
    ],
    ids=["first", "after_100_days", "injury", "used_up"],
)
def test_an_occupational_disease_is_paid_nine_months(
    started: date, before: int | None, pay: str | None
) -> None:
    """The 270th day is Sunday 15 March; an injury goes on to the recovery."""
    event = WorkInjuryEvent(
        injury_on=started,
        ended_on=date(2026, 4, 30),
        inail_ferie_pay=Decimal(0),
        disease_days_before=before,
    )
    paid = _paid("3", event).get("intg")
    assert paid == (None if pay is None else Decimal(pay))


def test_the_waiting_days_of_a_short_illness_are_paid_in_the_probation() -> None:
    """Art. 26 (p. 32): the 4.95% is given "all'operaio": 24 hours, 273.53 x 0.0495."""
    short = replace(_ILLNESS, ended_on=date(2026, 3, 4))
    on_trial = _on_trial(short, date(2026, 3, 31))
    assert _percentages(on_trial) == {"riposi_annui_sickness0": Decimal("13.54")}
