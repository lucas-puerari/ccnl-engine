"""Building crafts, operai: the pay of an illness and of an injury at work.

CCNL edilizia artigianato, print of 20 May 2025 (PDF 0c6e4b8d8ade...), PDF pages.
Level 3, March 2026: 1,426.72 + 517.85 = 1,944.57 / 173 = 11.240289 an hour; with
an indennità territoriale of 173.00 a month 12.240289.

Art. 27 (pp. 55-56), ill from Monday 2 to Wednesday 11 March, six days a week, a
sixth of 40 hours, 74.935260 a day (81.601927 with the indennità):
- days 1 to 3, over six days: 0.5495 x 3 = 1.6485: 123.53;
- days 4 to 10, INPS days but Sunday: 0.3795 x 6 = 2.277: 170.63;
- eight hours of unjustified absence in February take 8/173 off: 117.82, 162.74.
Art. 28 (pp. 57-58), injured on the 9th, unable until the 29th: twenty days at
0.2538 of a seventh of the week: 11.240289 x 40 / 7 x 5.076 = 326.03, 310.96 after
the same absence.
Art. 28 (pp. 56-57), an occupational disease: "nove mesi consecutivi", also in all in
twelve months: 274 days; past the 90th day 11.240289 x 40 / 7 x 0.0574 = 3.686815 a
day: fifteen days 55.30, the 31 of March 114.29.
Art. 87 (p. 132), a missed check: ten days lost, then half: eight payable days
from the 12th at 0.3795, 227.50, are 113.75.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_BASE = InpsSicknessBase(Decimal(2000), Decimal(0), paid_days=26)


def _paid(
    event: SicknessEpisode | WorkInjuryEvent, weekly: int | None = None
) -> dict[str, Decimal]:
    result = building_payslip(
        "edilizia-artigianato-cna 3 operaio", hours=80, weekly=weekly, events=(event,)
    )
    return {i.item_id.split("_evt0_")[-1]: i.amount for i in result.pay_items}


def _on_trial(
    event: SicknessEpisode | WorkInjuryEvent, until: date | None
) -> dict[str, Decimal]:
    """Return the month of a worker on trial ``until`` a day.

    Returns:
        The amounts by line.
    """
    result = building_payslip(
        "edilizia-artigianato-cna 3 operaio",
        hours=80,
        probation=until,
        events=(event,),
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


def _illness(ended: int, **facts: object) -> SicknessEpisode:
    return SicknessEpisode(
        episode_id="march",
        started_on=date(2026, 3, 2),
        ended_on=date(2026, 3, ended),
        inps_base=_BASE,
        **facts,  # type: ignore[arg-type]
    )


@pytest.mark.parametrize(
    ("absent", "weekly", "waiting", "later"),
    [
        (None, None, "123.53", "170.63"),
        (Decimal(8), None, "117.82", "162.74"),
        (None, 20, "61.77", "85.31"),
    ],
    ids=["whole", "after_an_absence", "half_time"],
)
def test_the_illness(
    absent: Decimal | None, weekly: int | None, waiting: str, later: str
) -> None:
    """The coefficients on a sixth of the week, less the hours of absence."""
    paid = _paid(_illness(11, unjustified_absence_hours_before=absent), weekly)
    assert (paid["crnz"], paid["intg"]) == (Decimal(waiting), Decimal(later))


@pytest.mark.parametrize(
    ("absent", "weekly", "pay"),
    [(None, None, "326.03"), (Decimal(8), None, "310.96"), (None, 20, "163.02")],
    ids=["whole", "after_an_absence", "half_time"],
)
def test_the_injury(absent: Decimal | None, weekly: int | None, pay: str) -> None:
    """A seventh of the week for each calendar day INAIL pays."""
    event = WorkInjuryEvent(
        injury_on=date(2026, 3, 9),
        ended_on=date(2026, 3, 29),
        inail_ferie_pay=Decimal(0),
        unjustified_absence_hours_before=absent,
    )
    assert _paid(event, weekly)["intg"] == Decimal(pay)


@pytest.mark.parametrize(
    ("started", "before", "pay"),
    [
        (date(2025, 6, 15), 0, "55.30"),
        (date(2025, 9, 23), 100, "55.30"),
        (date(2025, 6, 15), None, "114.29"),
        (date(2025, 9, 23), 274, None),
    ],
    ids=["first", "after_100_days", "injury", "used_up"],
)
def test_an_occupational_disease_is_paid_nine_months(
    started: date, before: int | None, pay: str | None
) -> None:
    """The 274th day is Sunday 15 March; an injury goes on to the recovery."""
    event = WorkInjuryEvent(
        injury_on=started,
        ended_on=date(2026, 4, 30),
        inail_ferie_pay=Decimal(0),
        disease_days_before=before,
    )
    assert _paid(event).get("intg") == (None if pay is None else Decimal(pay))


def test_a_missed_medical_check() -> None:
    """Nothing to the 11th and half after it."""
    paid = _paid(_illness(20, missed_check_on=date(2026, 3, 5)))
    assert paid.get("crnz", Decimal(0)) == 0
    assert paid["intg"] == Decimal("113.75")


def test_the_indennita_territoriale_is_in_the_base() -> None:
    """Arts. 25 and 27: 173.00 a month, 1.00 an hour: 81.601927 a day."""
    its = SecondLevelElement(
        "its",
        Decimal(173),
        SecondLevelAgreement.TERRITORIAL,
        date(2025, 5, 1),
        extra_months=False,
    )
    result = building_payslip(
        "edilizia-artigianato-cna 3 operaio",
        hours=80,
        events=(_illness(11),),
        elements=(its,),
    )
    paid = {i.item_id.split("_evt0_")[-1]: i.amount for i in result.pay_items}
    assert (paid["crnz"], paid["intg"]) == (Decimal("134.52"), Decimal("185.81"))


@pytest.mark.parametrize(
    ("probation", "pay"),
    [
        (date(2026, 3, 31), ["0", "0"]),
        # out of it from Friday the 6th: five payable days but Sunday the 8th
        (date(2026, 3, 5), ["0", "142.19"]),
        (date(2026, 3, 1), ["123.53", "170.63"]),
    ],
    ids=["whole", "ends_in_the_illness", "over"],
)
def test_an_illness_in_the_probation_is_not_paid(
    probation: date, pay: list[str]
) -> None:
    """Art. 27: "all'operaio e all'apprendista non in prova", nor the 18.5%."""
    paid = _on_trial(_illness(11), probation)
    assert [paid.get(k, Decimal(0)) for k in ("crnz", "intg")] == [
        Decimal(v) for v in pay
    ]


def test_the_percentages_of_an_illness_in_the_probation() -> None:
    """Art. 27: the 18.5% runs with the job kept, of who is out of the probation."""
    assert _percentages(_on_trial(_illness(11), date(2026, 3, 31))) == {}
    assert _percentages(_on_trial(_illness(11), None))


def test_an_injury_in_the_probation_keeps_the_percentage_alone() -> None:
    """Art. 28 (p. 58): no coefficient; the percentage of Art. 21, if confirmed."""
    injury = WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 29))
    after, on_trial = (_on_trial(injury, day) for day in (None, date(2026, 3, 31)))
    assert after["intg"] == Decimal("326.03")
    assert "intg" not in on_trial
    assert _percentages(on_trial) == _percentages(after)
    assert _percentages(on_trial)["cassa_edile_injury0"] == Decimal("66.54")


def test_the_waiting_days_of_a_short_illness_are_paid_in_the_probation() -> None:
    """Art. 27 (p. 56): the 4.95% is given "all'operaio": 24 hours, 269.77 x 0.0495."""
    short = _illness(4)
    on_trial = _on_trial(short, date(2026, 3, 31))
    assert _percentages(on_trial) == {"riposi_annui_sickness0": Decimal("13.35")}
