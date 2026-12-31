"""CED, CCNL of 9 March 2022: sickness, arts. 144, 145 and 149 (PDF pp. 96-97).

Art. 145 b): the employer tops up the INPS indemnity "in modo da raggiungere
complessivamente le seguenti misure: 1) 100% [...] per i primi tre giorni
(periodo di carenza); 2) 75% [...] per i giorni dal 4° al 20°; 3) 100% [...]
per i giorni dal 21° in poi della retribuzione giornaliera netta".  In each
calendar year the waiting days are paid "al 100% per i primi tre eventi di
malattia ed al 50% per il quarto e quinto evento", nothing "a partire dal sesto
evento"; a prognosis of 12 days, a hospital stay, the grave illnesses and a
pregnancy are left out of the count.  Art. 149: a holiday in the sickness
reaches 100% "della retribuzione di fatto", the gross pay.

Level 4, full time, 20 employees.  The worker pays INPS 9.75667% (9.19 + 0.30 +
0.26667), so the net measure divides the INPS share by 0.9024333.  Day:
1,732.26 / 26 in March 2026, 1,774.51 / 26 in December.

- 1 to 7 December, no INPS base stated: six days, 409.50.  Three waiting days
  204.75; the 4th, 5th and 7th 204.75, INPS half of it 102.38, integration
  153.56 - 102.38 / 0.9024333 = 153.56 - 113.45 = 40.11 (102.37 at 100% of the
  gross pay, the old rule).
- 2 to 31 March: 199.88 for the waiting days; days 4 to 20 (5 to 21 March,
  fifteen days) 999.38, INPS 499.69, integration 749.54 - 553.71 = 195.83;
  from day 21 (22 to 31 March, eight days) 533.00, INPS 355.30, integration
  533.00 - 393.71 = 139.29.  Integration 335.12.
- Three days in March: 199.88, from the fourth sickness of the year 99.94,
  from the sixth nothing.
- 3 to 8 December, the INPS base stated: 1,774.51 x 14 / 12 / 30 = 69.01 a
  day, half of it 34.50.  Waiting days to the 5th; INPS pays the 6th, a Sunday,
  and the 7th, 69.01, more than 75% of the one day of pay.  The Immacolata
  reaches 68.25 gross: 34.50 of INPS and 33.75, not 30.02 on the net measure.
- 31 December 2025 to 9 January 2026: a sickness has its rank in the year it
  begins.  The second and third waiting days are in January, 133.25: the 1st, a
  holiday, stays whole and the 2nd follows the rank, 66.63 + 33.31 = 99.94 for
  the fourth of 2025 and 66.63 for the sixth.  The count of 2026 leaves it out.
- A sickness of three days after an injury: 199.88, and 60% of the three days
  after the injury, 119.93 (art. 147).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("ced-assoced")

_ZERO = Decimal(0)


def _sick(
    start: date,
    days: int,
    *,
    exempt: bool = False,
    base: InpsSicknessBase | None = None,
) -> SicknessEpisode:
    return SicknessEpisode(
        f"s-{start}",
        start,
        start + timedelta(days=days - 1),
        short_absence_exempt=exempt,
        inps_base=base,
    )


def _run(
    sick: SicknessEpisode,
    *earlier: SicknessEpisode,
    injury: WorkInjuryEvent | None = None,
    month: int | None = None,
) -> PeriodResult:
    opening = PeriodState.zero()
    accrual = replace(opening.accrual, sickness_episodes=earlier)
    return run(
        "regular",
        month or sick.started_on.month,
        ccnl="ced-assoced",
        events=(sick,) if injury is None else (injury, sick),
        employment={"level_code": "4", "category": WorkerCategory.IMPIEGATO},
        opening=replace(opening, accrual=accrual),
    )


def test_denial_and_reduced_indemnity() -> None:
    """Art. 145 p. 96: denial leaves three waiting quotas, EUR 199.88.

    For hospital day 4 the normal INPS amount is EUR 33.31, reduced to
    EUR 13.33 without dependants; discharge day is paid in full by INPS.
    Employer top-up for both: 2 x (EUR 66.6254 x .75 - 33.3127/.9024333).
    """
    episode = _sick(date(2026, 3, 2), 4, exempt=True)
    denied = _run(replace(episode, inps_recognized=False))
    stay = _run(
        replace(
            _sick(date(2026, 3, 2), 5, exempt=True),
            hospital_stays=((date(2026, 3, 5), date(2026, 3, 6)),),
            has_dependants=False,
        )
    )
    assert _waiting(denied) == Decimal("199.88")
    (decision,) = [d for d in denied.decisions if d.capability == "sickness"]
    assert decision.inputs["employer_integration"] == _ZERO
    (decision,) = [d for d in stay.decisions if d.capability == "sickness"]
    assert decision.inputs["inps_indemnity"] == Decimal("46.64")
    assert decision.inputs["employer_integration"] == Decimal("26.11")


def _waiting(result: PeriodResult) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if i.item_id.endswith("_crnz")), _ZERO
    )


def _across() -> SicknessEpisode:
    return _sick(date(2025, 12, 31), 10)


def _earlier(count: int, year: int = 2026) -> list[SicknessEpisode]:
    return [_sick(date(year, 1, 5) + timedelta(days=7 * n), 2) for n in range(count)]


def test_a_week_of_sickness() -> None:
    """Three days whole, then 75% of the net pay."""
    result = _run(_sick(date(2026, 12, 1), 7))

    assert amount(result, "_abs") == Decimal("409.50")
    assert _waiting(result) == Decimal("204.75")
    assert amount(result, "_inps") == Decimal("102.38")
    assert amount(result, "_intg") == Decimal("40.11")


def test_the_whole_pay_is_back_from_day_21() -> None:
    """75% up to 21 March, the 20th day; 100% from the 22nd."""
    month = _run(_sick(date(2026, 3, 2), 30))
    twenty = _run(_sick(date(2026, 3, 2), 20))

    assert amount(twenty, "_intg") == Decimal("195.83")
    assert amount(month, "_intg") == Decimal("195.83") + Decimal("139.29")


@pytest.mark.parametrize(
    ("before", "paid"),
    [
        pytest.param(0, "199.88", id="first"),
        pytest.param(2, "199.88", id="third"),
        pytest.param(3, "99.94", id="fourth"),
        pytest.param(4, "99.94", id="fifth"),
        pytest.param(5, "0", id="sixth"),
        pytest.param(6, "0", id="seventh"),
    ],
)
def test_the_waiting_days_by_rank_in_the_year(before: int, paid: str) -> None:
    """100% up to the third sickness, 50% for two more, then nothing."""
    result = _run(_sick(date(2026, 3, 2), 3), *_earlier(before))

    assert _waiting(result) == Decimal(paid)


@pytest.mark.parametrize(
    ("before", "paid"),
    [
        pytest.param(2, "133.25", id="third"),
        pytest.param(3, "99.94", id="fourth"),
        pytest.param(5, "66.63", id="sixth"),
    ],
)
def test_a_sickness_over_two_years_keeps_its_rank(before: int, paid: str) -> None:
    """The waiting days of January by the rank in 2025."""
    result = _run(_across(), *_earlier(before, year=2025), month=1)

    assert _waiting(result) == Decimal(paid)


@pytest.mark.parametrize(
    ("in_the_year", "paid"),
    [(2, "199.88"), (3, "99.94")],
    ids=["third-of-2026", "fourth-of-2026"],
)
def test_a_new_year_starts_the_count_again(in_the_year: int, paid: str) -> None:
    """The sickness that began in December 2025 has no rank in 2026."""
    later = [_sick(date(2026, 1, 19) + timedelta(days=7 * n), 2) for n in range(3)]
    result = _run(_sick(date(2026, 3, 2), 3), _across(), *later[:in_the_year])

    assert _waiting(result) == Decimal(paid)


def test_an_exempt_sickness_keeps_its_waiting_days() -> None:
    """A hospital stay or a pregnancy is paid whole, the sixth as the first."""
    result = _run(_sick(date(2026, 3, 2), 3, exempt=True), *_earlier(5))

    assert _waiting(result) == Decimal("199.88")


def test_an_exempt_sickness_takes_no_rank() -> None:
    """Three before, one of them exempt: the next is the third, paid whole."""
    first, second, third = _earlier(3)
    result = _run(
        _sick(date(2026, 3, 2), 3),
        first,
        replace(second, short_absence_exempt=True),
        third,
    )

    assert _waiting(result) == Decimal("199.88")


def test_an_injury_takes_no_rank() -> None:
    """Two sicknesses and an injury: the next sickness is the third."""
    injury = WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 6))
    result = _run(_sick(date(2026, 3, 16), 3), *_earlier(2), injury=injury)

    assert _waiting(result) == Decimal("199.88") + Decimal("119.93")


def test_the_holiday_reaches_the_gross_pay() -> None:
    """The Immacolata costs the worker nothing: 68.25 with the INPS share."""
    base = InpsSicknessBase(
        theoretical_pay=Decimal("1774.51"), recurring_annual=Decimal(0)
    )
    eve = _run(_sick(date(2026, 12, 3), 5, base=base))
    holiday = _run(_sick(date(2026, 12, 3), 6, base=base))

    share = amount(holiday, "_inps") - amount(eve, "_inps")
    assert share == Decimal("34.50")
    assert amount(holiday, "_intg") == Decimal("68.25") - share


def test_the_days_of_the_year() -> None:
    """180 days "in un anno solare"; the bands as art. 145 b) prints them."""
    work = load_ccnl("ced-assoced").work_rules
    assert work is not None
    rules = work.sickness_rules
    assert rules is not None

    assert (rules.max_duration_days, rules.comporto_calendar_year) == (180, True)
    assert [(b.day_from, b.day_until) for b in rules.day_bands] == [(4, 21), (21, None)]
    assert rules.apprentices_excluded is False
