"""FIPE arts. 131 cc. 1, 4 and 6 and 133 c. 5, 2018 scan pp. 102-104.

"A tutto il personale assente nelle giornate di festività, per riposo
settimanale, per malattia, infortunio, dovrà essere corrisposta una giornata di
retribuzione contrattuale senza alcuna maggiorazione"; c. 6: "non è dovuto nei
casi di coincidenza delle festività sopra elencate con uno dei giorni di
sospensione dal servizio o dalla retribuzione per provvedimenti disciplinari";
art. 133 c. 5, for 4 November: "la integrazione delle indennità corrisposte
dagli Istituti medesimi fino a raggiungere il cento per cento della
retribuzione giornaliera".

Level 4: a day is 1,652.69 / 26 = 63.565 to May and 1,692.69 / 26 = 65.1035 in
November.

- Sick from Friday 3 to Monday 6 April 2026, Easter Monday: INPS pays an
  operaio nothing on a national holiday, so the employer pays the whole 63.57.
- Sick from 1 to 4 November, no longer a national holiday: INPS pays 80% of its
  base, 0.8 x (65.1035 + 1,692.69 x 2 / 300) = 61.11, the employer 3.99, 65.10.
- The same two sicknesses denied by INPS: the employer owes the whole day, 63.57
  and 65.10, and INPS nothing.
- Hurt on 31 October, absent to 4 November: 65.10 in all.
- Suspended from 1 to 3 November: Ognissanti, a Sunday, owes nothing; 4 November
  on the rest day of a suspension stays paid, art. 133 having no such comma.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    AbsenceEvent,
    InpsSicknessBase,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import Weekday, WorkerCategory
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING, MAIN, run

_CCNLS = pytest.mark.parametrize("ccnl", [MAIN, CATERING])
_OPERAIO = {"category": WorkerCategory.OPERAIO}


@_CCNLS
@pytest.mark.parametrize(
    ("first", "last", "month_pay", "inps", "employer"),
    [
        (date(2026, 4, 3), date(2026, 4, 6), "1652.69", "0", "63.57"),
        (date(2026, 11, 1), date(2026, 11, 4), "1692.69", "61.11", "3.99"),
    ],
    ids=["easter-monday", "fourth-of-november"],
)
def test_a_holiday_in_a_sickness_is_a_whole_day(
    ccnl: str, first: date, last: date, month_pay: str, inps: str, employer: str
) -> None:
    """The fourth day of the sickness reaches one twenty-sixth of the month."""
    base = InpsSicknessBase(
        theoretical_pay=Decimal(month_pay), recurring_annual=Decimal(0), paid_days=26
    )
    episode = SicknessEpisode("s", first, last, inps_recognized=True, inps_base=base)
    result = run(first.month, ccnl=ccnl, events=(episode,), employment=_OPERAIO)
    paid = {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }
    assert (paid.get("inps", Decimal(0)), paid["intg"]) == (
        Decimal(inps),
        Decimal(employer),
    )


@_CCNLS
@pytest.mark.parametrize(
    ("first", "last", "employer"),
    [
        (date(2026, 4, 3), date(2026, 4, 6), "63.57"),
        (date(2026, 11, 1), date(2026, 11, 4), "65.10"),
    ],
    ids=["easter-monday", "fourth-of-november"],
)
def test_a_holiday_in_a_denied_sickness_is_a_whole_day(
    ccnl: str, first: date, last: date, employer: str
) -> None:
    """Without the INPS indemnity the employer owes the twenty-sixth alone."""
    episode = SicknessEpisode("s", first, last, inps_recognized=False)
    result = run(first.month, ccnl=ccnl, events=(episode,), employment=_OPERAIO)
    paid = {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }
    assert "inps" not in paid
    assert paid["intg"] == Decimal(employer)


@_CCNLS
def test_the_fourth_of_november_in_a_work_injury_is_a_whole_day(ccnl: str) -> None:
    """The INAIL indemnity of the day is brought to one twenty-sixth."""
    injury = WorkInjuryEvent(date(2026, 10, 31), date(2026, 11, 4))
    result = run(11, ccnl=ccnl, events=(injury,), employment=_OPERAIO)
    due = ("_inail", "_intg")
    paid = [i.amount for i in result.pay_items if i.item_id.endswith(due)]
    assert sum(paid) == Decimal("65.10")


@_CCNLS
def test_the_list_of_the_clause_covers_no_other_holiday(ccnl: str) -> None:
    """The closed list of c. 1 has the patron saint and not 4 October."""
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    assert work.insured_absence is not None
    assert work.insured_absence.injury is not None
    for rule in (work.sickness_rules.holiday, work.insured_absence.injury.holiday):
        assert rule is not None
        assert rule.excluded_days == ("10-04",)
        assert rule.includes_patron_saint
        assert rule.gross_basis


@_CCNLS
@pytest.mark.parametrize(
    ("first", "rest", "due"),
    [(1, Weekday.SUNDAY, "0"), (2, Weekday.WEDNESDAY, "65.10")],
    ids=["ognissanti", "fourth-of-november"],
)
def test_a_holiday_in_a_disciplinary_suspension(
    ccnl: str, first: int, rest: Weekday, due: str
) -> None:
    """Art. 131 c. 6 takes its own holidays out, not that of art. 133."""
    event = AbsenceEvent(
        date(2026, 11, first),
        Decimal(16),
        end_date=date(2026, 11, first + 2),
        working_days=2,
        reason="disciplinary_suspension",
    )
    result = run(11, ccnl=ccnl, events=(event,), weekly_rest_day=rest)
    paid = [i.amount for i in result.pay_items if "sunday_holiday" in i.item_id]
    assert sum(paid) == Decimal(due)
