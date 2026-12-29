"""Terziario Confesercenti arts. 89, 157, 190 and 191 (text of 27 February 2026).

- Art. 190 (p. 136): "conservazione del posto per un periodo massimo di 180
  giorni in un anno solare", the words of the CCNL of Confcommercio, on which
  Cass. 20 February 2023 n. 5288, point 29, takes "l'anno solare
  (trecentosessantacinque giorni)" from any absence for illness: the 365 days
  that end on the sick day.  Level IV, 1,823.00 a month, ill without a break from
  1 September 2025: 30 + 31 + 30 + 31 + 31 + 27 days are the 180, to 27 February
  2026.  February is topped up for 27 days, March not at all.
- Art. 89 (p. 64): in a vertical part time "metà delle giornate lavorative
  concordate fra le parti in un anno solare".  Eight hours on Monday, Wednesday
  and Friday are 152 agreed days in the 365 to 8 July 2026, half of them 76.  Ill
  from 1 January to 29 June the worker has used 75: on Monday 6 July the 76th is
  paid, Wednesday is the 77th and is not.  In a horizontal one the 180 days are
  over.
- Art. 191 (p. 137): "Le indennità a carico del datore di lavoro non sono dovute
  se l'INPS non corrisponde per qualsiasi motivo l'indennità".  Ill from 2 to 13
  March 2026, denied: 3 x 70.1154 = 210.35 of the first three days, and not the
  8 x 25% x 70.1154 = 140.23 after them.  From Friday 3 to Wednesday 8 April the
  two working days of the first three, 140.23, and Easter Monday, 70.12, which
  rests on art. 195.
- Art. 157 (p. 120): "Nulla è dovuto ad alcun titolo [...] nel caso che la
  festività ricorra in un periodo di sospensione [...] in conseguenza di
  provvedimenti disciplinari o di assenza ingiustificata e comunque derivante da
  ogni altra causa imputabile al lavoratore stesso".  Sunday 1 November 2026 is
  Ognissanti and the day of the 4 November: two quotas of 1,858.00 / 26 = 71.46,
  142.92, or nothing.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PeriodState,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

pytestmark = pytest.mark.census("terziario-confesercenti")

_CCNL = "terziario-confesercenti"


def _paid(episode: SicknessEpisode, month: int) -> dict[str, Decimal]:
    """Return the amounts of the sickness by the suffix of their item.

    Returns:
        ``crnz`` the waiting days, ``intg`` the top-up, without the INPS share.
    """
    result = commercio_run(
        episode,
        month=month,
        ccnl_id=_CCNL,
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
    )
    return {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if i.item_id.endswith(("_crnz", "_intg"))
    }


@pytest.mark.parametrize(
    ("month", "last", "paid"),
    [(1, 31, "486.49"), (2, 28, "421.44"), (3, 31, None)],
    ids=["january", "february", "march"],
)
def test_the_year_of_art_190(month: int, last: int, paid: str | None) -> None:
    """The top-up ends on 27 February and does not start again on 1 January."""
    episode = SicknessEpisode("long", date(2025, 9, 1), date(2026, month, last))
    expected = {} if paid is None else {"intg": Decimal(paid)}

    assert _paid(episode, month) == expected


@pytest.mark.parametrize(
    ("first", "last", "paid"),
    [
        (date(2026, 3, 2), date(2026, 3, 13), {"crnz": "210.35"}),
        (date(2026, 4, 3), date(2026, 4, 8), {"crnz": "140.23", "intg": "70.12"}),
    ],
    ids=["march", "easter-monday"],
)
def test_the_illness_inps_denies(first: date, last: date, paid: dict[str, str]) -> None:
    """The waiting days and the holiday alone are paid."""
    episode = SicknessEpisode("s", first, last, inps_recognized=False)

    assert _paid(episode, first.month) == {k: Decimal(v) for k, v in paid.items()}


@pytest.mark.parametrize(
    ("reason", "owed"),
    [
        ("disciplinary_suspension", "0"),
        ("unjustified_absence", "0"),
        ("imputable_to_worker", "0"),
        ("unpaid_leave", "142.92"),
    ],
    ids=["suspended", "unjustified", "imputable", "another-reason"],
)
def test_the_holidays_the_worker_loses(reason: str, owed: str) -> None:
    """Two quotas of November, or none in an absence the worker causes."""
    absence = AbsenceEvent(
        date(2026, 11, 1),
        Decimal(16),
        end_date=date(2026, 11, 3),
        working_days=2,
        reason=reason,
    )
    result = commercio_run(absence, month=11, ccnl_id=_CCNL, level_code="IV")
    paid = [i.amount for i in result.pay_items if "sunday_holiday" in i.item_id]

    assert sum(paid, Decimal(0)) == Decimal(owed)


@pytest.mark.parametrize(
    ("pattern", "carenza"),
    [
        (
            WorkPattern(weekday_hours=tuple(Decimal(h) for h in (8, 0, 8, 0, 8, 0, 0))),
            [
                "2026-07-06..2026-07-07:carenza:index=1:units=2:inps=0:worker=1",
                "2026-07-08..2026-07-08:carenza:index=3:units=1:inps=0:worker=0",
            ],
        ),
        (None, ["2026-07-06..2026-07-08:carenza:index=1:units=3:inps=0:worker=0"]),
    ],
    ids=["vertical", "horizontal"],
)
def test_the_comporto_of_art_89(
    pattern: WorkPattern | None, carenza: list[str]
) -> None:
    """The agreed days in a vertical part time, the calendar in the others."""
    zero = PeriodState.zero()
    earlier = SicknessEpisode("earlier", date(2026, 1, 1), date(2026, 6, 29))
    opening = replace(
        zero,
        accrual=replace(
            zero.accrual,
            sickness_episodes=(earlier,),
            sickness_known_from=date(2025, 1, 1),
        ),
    )
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EMPLOYER,
            period_id=PeriodId(year=2026, month=7),
            payment_date=date(2026, 7, 27),
            ccnl_id=_CCNL,
            level_code="IV",
            category=WorkerCategory.IMPIEGATO,
            opening_state=opening,
            events=(SicknessEpisode("july", date(2026, 7, 6), date(2026, 7, 10)),),
            employment_period=EmploymentPeriod(date(2020, 1, 1), None),
            weekly_hours=WeeklyHours(Decimal(24)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            work_pattern=pattern,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (decision,) = (d for d in result.decisions if d.capability == "sickness")

    assert all(part in str(decision.inputs["segments"]) for part in carenza)
