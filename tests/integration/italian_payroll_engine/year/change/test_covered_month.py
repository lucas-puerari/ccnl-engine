"""Month-room reconciliation and calendar INPS in the 2026 year plan."""

from __future__ import annotations

from calendar import monthrange
from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Headcount,
    PayrollEngine,
    PeriodFacts,
)
from italian_payroll_engine.events import (
    InpsSicknessBase,
    MaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentChange,
    PeriodState,
    WeeklyHours,
    WorkerCategory,
)
from tests.integration.italian_payroll_engine.year.change.test_services import (
    _EMPLOYMENT,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent

_COMMERCE = "commercio-confcommercio"
_BUILDING = "edilizia-ance-impiegati"
_THERMAL = "aziende-termali-federterme"
_DOMESTIC = "lavoro-domestico-convivente"


def _regular(
    agreement: str,
    month: int,
    level: str,
    events: tuple[WorkEvent, ...],
    *,
    hours: int = 40,
    change: tuple[str, int] | None = None,
    earlier: dict[int, PeriodFacts] | None = None,
) -> tuple[Decimal, dict[str, Decimal]]:
    """Run the specified regular month in the 2026 competence year.

    Returns:
        The monthly salary and the amounts posted by the events.
    """
    contributions = ContributableHours(Decimal(100)) if agreement == _DOMESTIC else None
    changes = (
        ()
        if change is None
        else (
            EmploymentChange(
                date(2026, month, 16),
                level_code=change[0],
                weekly_hours=WeeklyHours(Decimal(change[1])),
            ),
        )
    )
    plan = CompetenceYearPlan(
        year=2026,
        employment=replace(
            _EMPLOYMENT,
            ccnl_id=agreement,
            level_code=level,
            category=WorkerCategory.IMPIEGATO,
            weekly_hours=WeeklyHours(Decimal(hours)),
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
        opening_state=PeriodState.zero(),
        employment_changes=changes,
        default_facts=PeriodFacts(contributable_hours=contributions),
        periods={
            **(earlier or {}),
            month: PeriodFacts(events=events, contributable_hours=contributions),
        },
    )
    year = PayrollEngine.bundled().calculate_competence_year(plan)
    (result,) = (
        r for r in year.period_results if r.payment_date == date(2026, month, 28)
    )
    salary = sum(
        (
            p.amount
            for p in result.pay_items
            if p.item_id.startswith(("base_salary_", "allowance_"))
        ),
        Decimal(0),
    )
    return salary, {
        p.item_id.partition("_evt")[2]: p.amount
        for p in result.pay_items
        if "_evt" in p.item_id
    }


@pytest.mark.parametrize(
    ("agreement", "month", "levels", "hours", "first", "pay", "inps", "top_up"),
    [
        (_COMMERCE, 7, ("3", "4"), (40, 40), "990.92", "1878.06", "548.17", "211.17"),
        (_COMMERCE, 7, ("4", "3"), (40, 40), "890.84", "1885.46", "609.75", "242.73"),
        (_COMMERCE, 7, ("4", "4"), (40, 20), "890.84", "1319.76", "274.08", "90.95"),
        (_COMMERCE, 7, ("4", "4"), (20, 40), "445.43", "1352.76", "548.17", "231.36"),
        (_BUILDING, 3, ("4", "3"), (40, 40), "969.20", "2033.80", "0", "1064.60"),
        (_BUILDING, 3, ("3", "4"), (40, 40), "916.55", "2044.14", "0", "1127.59"),
        (_BUILDING, 7, ("3", "3"), (40, 20), "1008.20", "1464.99", "0", "456.79"),
        (_BUILDING, 7, ("3", "3"), (20, 40), "504.11", "1508.09", "0", "1003.98"),
        (_BUILDING, 7, ("3", "4"), (40, 40), "1008.20", "2041.44", "0", "1033.24"),
        (_THERMAL, 7, ("3", "4"), (40, 40), "873.36", "1666.03", "493.15", "246.20"),
        (_THERMAL, 7, ("4", "3"), (40, 40), "820.64", "1670.57", "524.84", "268.34"),
        (_THERMAL, 7, ("4", "4"), (40, 20), "820.64", "1194.72", "246.58", "100.84"),
        (_THERMAL, 7, ("4", "4"), (20, 40), "410.32", "1229.85", "493.15", "273.06"),
        (_DOMESTIC, 3, ("BS", "CS"), (40, 40), "526.70", "1129.02", "0", "0"),
        (_DOMESTIC, 3, ("CS", "BS"), (40, 40), "596.92", "1118.21", "0", "0"),
    ],
)
def test_only_the_closing_part_balances_a_month_of_sickness(
    agreement: str,
    month: int,
    levels: tuple[str, str],
    hours: tuple[int, int],
    first: str,
    pay: str,
    inps: str,
    top_up: str,
) -> None:
    """Use dated quotas before the change, then subtract from the monthly salary.

    July starts with 13/26 of Commercio pay (1,981.84 or 1,781.68) or
    88/173.33 of Termali pay (1,720.22 or 1,616.38). ANCE uses 80/173
    in March or 88/173 in July (2,095.89 at 4 and 1,982.05 at 3).
    Domestic uses 15/30 (1,053.40 or 1,193.84). Halve the chain first at
    20 hours and round by component. INPS uses unadjusted quota bands;
    Commercio and Termali subtract grossed INPS from the closing target.
    """
    episode = SicknessEpisode(
        "s", date(2026, month, 1), date(2026, month, monthrange(2026, month)[1])
    )
    salary, items = _regular(
        agreement,
        month,
        levels[0],
        (episode,),
        hours=hours[0],
        change=(levels[1], hours[1]),
    )
    assert salary == Decimal(pay)
    assert items["0_abs"] == Decimal(first)
    assert items["0_from_16_abs"] == Decimal(pay) - Decimal(first)
    assert items.get("0_from_16_inps", Decimal(0)) == Decimal(inps)
    assert items.get("0_from_16_intg", Decimal(0)) == Decimal(top_up)
    if agreement == _BUILDING:
        assert items["0_crnz"] + items["0_intg"] + items["0_from_16_intg"] == salary


@pytest.mark.parametrize(
    ("month", "levels", "end", "pay", "first", "middle", "last", "inps", "top_up"),
    [
        (7, ("3", "4"), 18, "1878.06", "990.92", "205.58", "681.56", "239.85", "91.21"),
        (
            2,
            ("4", "3"),
            21,
            "1881.76",
            "822.32",
            "457.34",
            "602.10",
            "114.34",
            "153.37",
        ),
    ],
)
def test_a_weekend_between_episodes_does_not_prevent_closing(
    month: int,
    levels: tuple[str, str],
    end: int,
    pay: str,
    first: str,
    middle: str,
    last: str,
    inps: str,
    top_up: str,
) -> None:
    """Sundays do not count: take 13+3 quotas in July or 12+6 in February.

    The second episode takes 1,878.06 - 990.92 - 205.58 in July and
    1,881.76 - 822.32 - 457.34 in February. Its 50% INPS excludes the
    first three waiting units; the employer target for the rest is 75%.
    """
    salary, items = _regular(
        _COMMERCE,
        month,
        levels[0],
        (
            SicknessEpisode("a", date(2026, month, 1), date(2026, month, end)),
            SicknessEpisode(
                "b",
                date(2026, month, end + 2),
                date(2026, month, monthrange(2026, month)[1]),
            ),
        ),
        change=(levels[1], 40),
    )
    assert salary == Decimal(pay)
    assert tuple(
        items[k] for k in ("0_abs", "0_from_16_abs", "1_abs", "1_inps", "1_intg")
    ) == tuple(map(Decimal, (first, middle, last, inps, top_up)))


@pytest.mark.parametrize(
    ("agreement", "month", "pay", "sick", "inps", "top_up"),
    [
        (_COMMERCE, 7, "1781.68", "890.84", "886.88", "0"),
        (_BUILDING, 3, "2095.89", "969.20", "1043.29", "83.40"),
        (_BUILDING, 7, "2095.89", "1066.11", "1043.29", "0"),
        (_THERMAL, 3, "1581.38", "729.88", "787.18", "0"),
        (_THERMAL, 7, "1616.38", "820.64", "804.60", "0"),
    ],
)
def test_sickness_and_maternity_close_an_unchanged_month(
    agreement: str, month: int, pay: str, sick: str, inps: str, top_up: str
) -> None:
    """Sickness takes 13/26 or 80 or 88 hours; maternity takes the balance.

    INPS still pays 16 calendar days at 80% of 14/12 of the monthly pay
    divided by 30. ANCE makes up the shortfall to the closing deduction.
    """
    salary, items = _regular(
        agreement,
        month,
        "4",
        (
            SicknessEpisode("s", date(2026, month, 1), date(2026, month, 15)),
            MaternityLeaveEvent(date(2026, month, 16), date(2026, month, 31)),
        ),
    )
    assert salary == Decimal(pay)
    assert items["0_abs"] == Decimal(sick)
    assert items["1_abs"] == Decimal(pay) - Decimal(sick)
    assert items["1_inps"] == Decimal(inps)
    assert items.get("1_intg", Decimal(0)) == Decimal(top_up)


@pytest.mark.parametrize(
    ("agreement", "pay", "sick", "waiting", "top_up"),
    [
        (_BUILDING, "2095.89", "290.75", "193.85", "254.42"),
        (_THERMAL, "1616.38", "223.81", "149.21", "85.99"),
    ],
)
def test_sickness_and_injury_cover_july(
    agreement: str, pay: str, sick: str, waiting: str, top_up: str
) -> None:
    """The injury on Saturday takes no quota; three sick days are 24 hours.

    The injury closes the room without changing INAIL. The waiting pay
    stays on its dated quota and the full-pay top-up follows the deduction.
    """
    salary, items = _regular(
        agreement,
        7,
        "4",
        (
            SicknessEpisode("s", date(2026, 7, 1), date(2026, 7, 3)),
            WorkInjuryEvent(date(2026, 7, 4), date(2026, 7, 31)),
        ),
    )
    assert salary == Decimal(pay)
    assert items["0_abs"] == Decimal(sick)
    assert items["1_abs"] == Decimal(pay) - Decimal(sick)
    assert items["1_crnz"] == Decimal(waiting)
    assert items["1_intg"] == Decimal(top_up)
    assert "1_inail" not in items


@pytest.mark.parametrize(
    ("end", "deduction", "later", "total"),
    [
        (27, "793.97", "639.93", "1226.59"),
        (30, "924.75", "799.92", "1386.58"),
    ],
)
def test_calendar_inps_counts_the_weekend_with_zero_ccnl_units(
    end: int, deduction: str, later: str, total: str
) -> None:
    """The daily base is (1,800 + (3,600 + 2 x 1,800)/12)/30 = 80.

    The first 12 paid days yield 480 at 50%. November 14 and 15 add
    106.66 at 66.66%. The 66.66% band rounds once across the change:
    14 or 17 days at 53.328 yield 746.59 or 906.58.
    """
    episode = SicknessEpisode(
        "s",
        date(2026, 10, 25),
        date(2026, 11, end),
        inps_base=InpsSicknessBase(Decimal(1800), Decimal(3600)),
    )
    salary, items = _regular(
        _THERMAL,
        11,
        "4",
        (episode,),
        change=("3", 40),
        earlier={10: PeriodFacts(events=(episode,))},
    )
    assert salary == Decimal("1670.78")
    assert items["0_abs"] == Decimal("746.03")
    assert items["0_from_16_abs"] == Decimal(deduction)
    assert items["0_inps"] == Decimal("586.66")
    assert items["0_from_16_inps"] == Decimal(later)
    assert items["0_inps"] + items["0_from_16_inps"] == Decimal(total)


@pytest.mark.parametrize(
    ("month", "pay", "deduction", "inps"),
    [
        (2, "1781.68", "1781.68", "833.70"),
        (11, "1816.68", "1816.68", "896.67"),
    ],
)
def test_one_sickness_of_the_whole_month_takes_all_its_pay(
    month: int, pay: str, deduction: str, inps: str
) -> None:
    """24 days of February and 25 of November by 26 leave no pay of the month."""
    episode = SicknessEpisode(
        "s", date(2026, month, 1), date(2026, month, monthrange(2026, month)[1])
    )
    salary, items = _regular(_COMMERCE, month, "4", (episode,))
    assert salary == Decimal(pay)
    assert items["0_abs"] == Decimal(deduction)
    assert items["0_inps"] == Decimal(inps)
