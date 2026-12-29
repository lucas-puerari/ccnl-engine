"""Building cooperatives and building PMI, operai: illness, injury, marriage, weather.

Cooperatives: CCNL of 24 May 2004 (CNEL 657), renewal of 24 June 2008 (CNEL 985).
PMI: text of Confapi Aniem of 15 April 2025, PDF pages.  Level 3, March 2026: an hour is
1,964.85 / 173 = 11.357514 and 1,934.38 / 173 = 11.181387.

- Illness (coop art. 66, PMI art. 26, pp. 60-61), Monday 2 to Wednesday 11 March, a
  sixth of 40 hours, 75.716763 and 74.542583 a day: days 1-3 0.5495 x 3, days 4-10
  0.3795 x 6; eight unjustified hours of February take 8/173 off.  "Non in prova".
- Injury (coop art. 67, PMI art. 27, pp. 62-63), on the 9th until the 29th: 0.2538 of
  a seventh of the week for every day: PMI twenty days beside the 60% of the law.  The
  coops are guaranteed the whole pay on the first three, 24 hours, 272.58, and have
  the coefficient on the other seventeen.  From the 91st day 0.0574.
- An occupational disease of the PMI: nine months, 274 days.
- A missed check: ten days lost, then half: eight payable days from the 12th.
- Marriage: PMI art. 28 (p. 63) 104 hours, 1,162.86; the coops count the hours of the
  leave in those of the month (art. 68), the INPS allowance 7/26 of it.
- Weather (coop arts. 49-50, PMI arts. 8-9, p. 33): 1,708.44 / 176 = 9.707045 an hour,
  less 5.84%; an hour is (point 3 x 1.2345 + 10.33) / 173, 14.080567 and 13.863138.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    InsuredPermitKind,
    SicknessEpisode,
    WeatherStopDay,
    WeatherStopEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import SecondLevelAgreement, SecondLevelElement
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census(
    "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"
)

_COOP = "edilizia-cooperative-ancpl 3 operaio"
_PMI = "edilizia-pmi-confapi-aniem 3 operaio"
_BOTH = pytest.mark.parametrize("who", [_COOP, _PMI], ids=["coop", "pmi"])
_LAST = date(2026, 3, 31)
_ZERO = Decimal(0)


def _paid(
    who: str, event: WorkEvent, hours: int = 80, **facts: object
) -> dict[str, Decimal]:
    """Return the month of March 2026 with ``event``.

    Returns:
        The amounts by line, those of the event by their own suffix.
    """
    result = building_payslip(who, hours=hours, events=(event,), **facts)  # type: ignore[arg-type]
    return {
        i.item_id.split("_evt0_")[-1].split("_2026")[0]: i.amount
        for i in result.pay_items
    }


def _illness(ended: int, **facts: object) -> SicknessEpisode:
    return SicknessEpisode(
        episode_id="march",
        started_on=date(2026, 3, 2),
        ended_on=date(2026, 3, ended),
        inps_base=InpsSicknessBase(Decimal(2000), Decimal(0), paid_days=26),
        **facts,  # type: ignore[arg-type]
    )


def _injury(absent: Decimal | None = None) -> WorkInjuryEvent:
    return WorkInjuryEvent(
        injury_on=date(2026, 3, 9),
        ended_on=date(2026, 3, 29),
        inail_ferie_pay=_ZERO,
        unjustified_absence_hours_before=absent,
    )


def _percentages(paid: dict[str, Decimal]) -> dict[str, Decimal]:
    """Return the 4.95% and the 18.5% the absence adds.

    Returns:
        The amounts of the lines of the sick or injury days.
    """
    return {
        code: amount
        for code, amount in paid.items()
        if ("_sickness" in code or "_injury" in code) and not code.endswith("_accrual")
    }


@pytest.mark.parametrize(
    ("who", "absent", "weekly", "waiting", "later"),
    [
        (_COOP, None, None, "124.82", "172.41"),
        (_COOP, Decimal(8), None, "119.05", "164.43"),
        (_COOP, None, 20, "62.41", "86.20"),
        (_PMI, None, None, "122.88", "169.73"),
        (_PMI, Decimal(8), None, "117.20", "161.88"),
        (_PMI, None, 20, "61.44", "84.87"),
    ],
    ids=["coop", "coop_absent", "coop_half", "pmi", "pmi_absent", "pmi_half"],
)
def test_the_illness(
    who: str, absent: Decimal | None, weekly: int | None, waiting: str, later: str
) -> None:
    """The coefficients on a sixth of the week, less the hours of absence."""
    event = _illness(11, unjustified_absence_hours_before=absent)
    paid = _paid(who, event, weekly=weekly)
    assert (paid["crnz"], paid["intg"]) == (Decimal(waiting), Decimal(later))


@pytest.mark.parametrize(
    ("who", "pay"),
    [(_COOP, ("135.81", "187.59")), (_PMI, ("133.87", "184.91"))],
    ids=["coop", "pmi"],
)
def test_the_indennita_territoriale_is_in_the_base(
    who: str, pay: tuple[str, str]
) -> None:
    """173.00 a month, 1.00 an hour more."""
    its = SecondLevelElement(
        "its",
        Decimal(173),
        SecondLevelAgreement.TERRITORIAL,
        date(2025, 5, 1),
        extra_months=False,
    )
    paid = _paid(who, _illness(11), elements=(its,))
    assert (paid["crnz"], paid["intg"]) == tuple(Decimal(v) for v in pay)


@pytest.mark.parametrize(
    ("who", "missed"), [(_COOP, "114.94"), (_PMI, "113.16")], ids=["coop", "pmi"]
)
def test_a_missed_medical_check(who: str, missed: str) -> None:
    """Coop art. 24, PMI art. 99: nothing to the 11th and half after it."""
    paid = _paid(who, _illness(20, missed_check_on=date(2026, 3, 5)))
    assert paid.get("crnz", _ZERO) == 0
    assert paid["intg"] == Decimal(missed)


@pytest.mark.parametrize(
    ("who", "probation", "pay"),
    [
        (_COOP, _LAST, ("0", "0")),
        (_COOP, date(2026, 3, 5), ("0", "143.67")),
        (_COOP, date(2026, 3, 1), ("124.82", "172.41")),
        (_PMI, _LAST, ("0", "0")),
        (_PMI, date(2026, 3, 5), ("0", "141.44")),
        (_PMI, date(2026, 3, 1), ("122.88", "169.73")),
    ],
    ids=["coop_on", "coop_ends", "coop_over", "pmi_on", "pmi_ends", "pmi_over"],
)
def test_an_illness_in_the_probation_is_not_paid(
    who: str, probation: date, pay: tuple[str, str]
) -> None:
    """Out of it from Friday the 6th: five payable days, not Sunday the 8th."""
    paid = _paid(who, _illness(11), probation=probation)
    found = (paid.get("crnz", _ZERO), paid.get("intg", _ZERO))
    assert found == tuple(Decimal(v) for v in pay)


@pytest.mark.parametrize(
    ("who", "cassa", "riposi"),
    [(_COOP, "134.47", "13.49"), (_PMI, "132.39", "13.28")],
    ids=["coop", "pmi"],
)
def test_the_percentages_of_an_illness(who: str, cassa: str, riposi: str) -> None:
    """The 18.5% of 64 hours, not on trial; the 4.95% of three days always."""
    after = _percentages(_paid(who, _illness(11)))
    assert after == {"cassa_edile_sickness0": Decimal(cassa)}
    assert _percentages(_paid(who, _illness(11), probation=_LAST)) == {}
    short = _percentages(_paid(who, _illness(4), probation=_LAST))
    assert short == {"riposi_annui_sickness0": Decimal(riposi)}


@pytest.mark.parametrize(
    ("absent", "weekly", "pay"),
    [(None, None, "324.32"), (Decimal(8), None, "309.33"), (None, 20, "162.16")],
    ids=["whole", "after_an_absence", "half_time"],
)
def test_the_injury_of_the_pmi(
    absent: Decimal | None, weekly: int | None, pay: str
) -> None:
    """Twenty calendar days of the coefficient beside the 60% of the law."""
    paid = _paid(_PMI, _injury(absent), weekly=weekly)
    assert paid["intg"] == Decimal(pay)
    # 24 hours of 1,944.71 / 173 at 60%, 161.87, half of it on half a week
    assert paid["crnz"] == (Decimal("161.87") if weekly is None else Decimal("80.94"))


@pytest.mark.parametrize(
    ("weekly", "first", "later"),
    [(None, "272.58", "280.02"), (20, "136.29", "140.01")],
    ids=["whole", "half_time"],
)
def test_the_injury_of_the_cooperatives(
    weekly: int | None, first: str, later: str
) -> None:
    """The whole pay of point 3 for three days, then the coefficient."""
    paid = _paid(_COOP, _injury(), weekly=weekly)
    assert (paid["crnz"], paid["intg"]) == (Decimal(first), Decimal(later))


def test_the_cooperative_advances_the_indemnity_of_inail() -> None:
    """Art. 67: "sia per la parte a carico dell'INAIL"; the PMI text does not."""
    assert _paid(_COOP, _injury())["inail"] > 0
    assert "inail" not in _paid(_PMI, _injury())


@pytest.mark.parametrize(
    ("who", "percentages"),
    [
        (_COOP, ("4.50", "8.10", "67.24", "73.96")),
        (_PMI, ("4.43", "7.97", "66.19", "72.81")),
    ],
    ids=["coop", "pmi"],
)
def test_the_percentages_of_an_injury(who: str, percentages: tuple[str, ...]) -> None:
    """4.95% of the day, 2.97% of three; 18.5% and 7.4%.  On trial they stay."""
    lines = (
        "riposi_annui_injury0",
        "riposi_annui_injury1",
        "cassa_edile_injury0",
        "cassa_edile_injury1",
    )
    found = _paid(who, _injury())
    on_trial = _paid(who, _injury(), probation=_LAST)
    assert tuple(str(found[x]) for x in lines) == percentages
    assert tuple(str(on_trial[x]) for x in lines) == percentages
    assert "intg" not in on_trial


@pytest.mark.parametrize(
    ("who", "before", "pay"),
    [
        (_COOP, None, "115.48"),
        (_COOP, 0, "115.48"),
        (_PMI, None, "113.69"),
        (_PMI, 0, "55.01"),
    ],
    ids=["coop_injury", "coop_disease", "pmi_injury", "pmi_disease"],
)
def test_past_the_ninetieth_day(who: str, before: int | None, pay: str) -> None:
    """0.0574 a day: 31 days, or fifteen to the 274th of a disease of the PMI."""
    event = WorkInjuryEvent(
        injury_on=date(2025, 6, 15),
        ended_on=date(2026, 4, 30),
        inail_ferie_pay=_ZERO,
        disease_days_before=before,
    )
    assert _paid(who, event)["intg"] == Decimal(pay)


_LEAVE = DisabilityPermitEvent(
    tuple(date(2026, 3, day) for day in range(2, 17)), kind=InsuredPermitKind.MARRIAGE
)


def test_the_marriage_leave_of_the_pmi() -> None:
    """104 hours: INPS 1,934.38 x 7 / 26 = 520.79 and the firm the other 642.07."""
    paid = _paid(_PMI, _LEAVE, 88)
    assert (paid["inps"], paid["intg"]) == (Decimal("520.79"), Decimal("642.07"))
    assert paid["riposi_annui"] == Decimal("48.71")


def test_the_marriage_leave_of_the_cooperatives() -> None:
    """The month of 176 hours as if worked: 531.78 of INPS in place of as much.

    1,964.85 x 176 / 173 = 1,998.92: 98.95 and 369.80 of percentages.
    """
    paid = _paid(_COOP, _LEAVE, 176)
    assert (paid["inps"], paid["abs"]) == (Decimal("531.78"), Decimal("531.78"))
    assert (paid["riposi_annui"], paid["cassa_edile"]) == (
        Decimal("98.95"),
        Decimal("369.80"),
    )
    leave = building_payslip(_COOP, hours=176, events=(_LEAVE,))
    whole = building_payslip(_COOP, hours=176)
    # 9.49% of 531.78, which owes no contributions, is 50.47
    saved = (
        whole.contribution_breakdown.employee - leave.contribution_breakdown.employee
    )
    assert abs(saved - Decimal("50.47")) < 1


@pytest.mark.parametrize(
    ("who", "pending", "advance", "firm"),
    [
        (_COOP, 0, "36.56", "17.49"),
        (_COOP, 150, "36.56", "17.49"),
        (_PMI, 0, "36.56", "16.62"),
        (_PMI, 148, "18.28", "16.62"),
        (_PMI, 150, None, "16.62"),
    ],
)
def test_four_hours_of_rain_on_the_site(
    who: str, pending: int, advance: str | None, firm: str
) -> None:
    """The advance of the PMI stops at 150 hours; the coops set no limit."""
    day = WeatherStopDay(date(2026, 3, 3), Decimal(4), Decimal(4))
    paid = _paid(who, WeatherStopEvent((day,), Decimal(pending)), 172)
    assert paid.get("inps") == (None if advance is None else Decimal(advance))
    assert paid["site"] == Decimal(firm)


@_BOTH
@pytest.mark.parametrize("hours", [0, 40])
def test_a_month_of_rain_is_not_under_the_minimum(who: str, hours: int) -> None:
    """The hours of the stop owe no contributions: no question of the minimale."""
    working = [n for n in range(2, 32) if n % 7 not in {0, 1}]
    stops = tuple(
        WeatherStopDay(date(2026, 3, n), Decimal(8), _ZERO)
        for n in working[hours // 8 :]
    )
    result = building_payslip(
        who, hours=hours, events=(WeatherStopEvent(stops, _ZERO),)
    )
    assert not [i for i in result.issues if "minim" in i.code or "weather" in i.code]
