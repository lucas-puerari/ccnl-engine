"""Telecomunicazioni: the special part on the CRM/BPO firms.

Coordinated text of the CCNL of 11 November 2025, PDF pp. 155-156: "Tabella a)
Misura e decorrenze dell'incremento del TEM", five increases from 1 April 2026,
and "Tabella b)" with the minimum each leads to and the sector element.  Levels
by the table of Allegato 9 (p. 203): the 2nd, 3rd and 4th level are B1, B2 and
B3 here, with the prefix CRM in the data.

April 2026: 1,345.28 + 24.28 = 1,369.56 (1st), 1,496.31 + 28.65 = 1,524.96,
1,630.14 + 32.48 = 1,662.62, 1,760.82 + 36.05 = 1,796.87, 1,898.73 + 40.00 =
1,938.73 (5th), 1,962.41 + 41.86 = 2,004.27, 2,207.43 + 48.94 = 2,256.37,
2,419.25 + 54.99 = 2,474.24 with 59.39 (7th) or 98.13 (quadri) on top.
December 2026 adds the second increase, 35.00 at the 5th level: 1,973.73.

DECLARED READING for January to March 2026, without a table: the April minimum
less its increase, 1,898.73 - 50.00 + 40.00 = 1,888.73 at the 5th level.

Steps (p. 104): 23.24 at the 3rd level.  Supplementary hours (p. 132): "una
quota oraria della retribuzione maggiorata del 15%".  Notice on a change of
contractor (p. 136): 15 days from the employer.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import InvalidInputError, PayrollEngine, PeriodResult
from italian_payroll_engine.events import (
    NoticeIndemnityEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.working_time.models import WorkKind
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    cents,
    events_pay,
    run_tlc,
)

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.models import TimeSupplements

pytestmark = pytest.mark.census("telecomunicazioni-asstel")

_CRM = {"subsector": "crm_bpo"}
_DAY = date(2026, 4, 9)


def _pay(result: PeriodResult) -> Decimal:
    names = ("base_salary", "allowance_ERS_SETTORE", "allowance_ERS")
    paid = cents(result, *names, "allowance_IND_FUN")
    return sum((Decimal(a) for a in paid.values()), Decimal(0))


@pytest.mark.parametrize(
    ("level", "january", "april", "december"),
    [
        ("CRM-A1", "1339.44", "1369.56", "1390.64"),
        ("CRM-B1", "1489.42", "1524.96", "1549.84"),
        ("CRM-B2", "1622.26", "1662.62", "1690.87"),
        ("CRM-B3", "1751.79", "1796.87", "1828.42"),
        ("CRM-C1", "1888.73", "1938.73", "1973.73"),
        ("CRM-C2", "1951.94", "2004.27", "2040.90"),
        ("CRM-C3", "2195.30", "2256.37", "2299.12"),
        ("CRM-C4", "2464.96", "2533.63", "2581.70"),
        ("CRM-D1", "2503.70", "2572.37", "2620.44"),
    ],
)
def test_the_table_of_the_special_part(
    level: str, january: str, april: str, december: str
) -> None:
    """Minimum and sector element, with the element of the 7th level and quadri."""
    paid = [_pay(run_tlc(m, level=level, employer=_CRM)) for m in (1, 4, 12)]

    assert paid == [Decimal(january), Decimal(april), Decimal(december)]


@pytest.mark.parametrize(
    ("level", "employer"), [("B1", _CRM), ("CRM-B1", {})], ids=["general", "crm"]
)
def test_a_level_of_the_other_part_is_refused(
    level: str, employer: dict[str, str]
) -> None:
    """B1 is the 3rd level in the general part and the 2nd in the special one."""
    with pytest.raises(InvalidInputError, match="crm_bpo"):
        run_tlc(4, level=level, employer=employer)


def test_d1_is_a_quadro() -> None:
    """CRM Art. 4 p. 151: 'attribuita la qualifica di “Quadro”', EUR 98.13.

    April p. 156: 2419.25 + 54.99 + 98.13 = EUR 2572.37, even without
    stating the category separately.
    """
    levels = PayrollEngine.bundled().list_levels(
        "telecomunicazioni-asstel", subsector="crm_bpo"
    )
    assert (
        next(level for level in levels if level.code == "CRM-D1").category
        is WorkerCategory.QUADRO
    )
    result = run_tlc(4, level="CRM-D1", employer=_CRM, employment={"category": None})
    assert _pay(result) == Decimal("2572.37")


def test_an_unstated_activity_is_paid_by_the_general_part_with_a_notice() -> None:
    """The run says that the CRM/BPO firms have another table."""
    result = run_tlc(4)

    assert _pay(result) == Decimal("1988.73")
    assert any("crm_bpo" in str(i) for i in result.issues)


def test_a_step_of_the_third_level() -> None:
    """One two-year step at the 3rd level, 23.24."""
    result = run_tlc(4, level="CRM-B2", employer=_CRM, hired=date(2023, 6, 1))

    assert cents(result, "seniority") == {"seniority": "23.24"}


@pytest.mark.parametrize(
    ("level", "employer", "paid"),
    [
        ("A1", {}, "0.00"),
        ("CRM-A1", _CRM, "0.00"),
        ("A2", {}, "21.54"),
        ("CRM-B1", _CRM, "21.54"),
    ],
)
def test_the_first_level_has_no_step(
    level: str, employer: dict[str, str], paid: str
) -> None:
    """P. 104: the last row is "2°(A2)   2°(B1)   21,54"."""
    result = run_tlc(4, level=level, employer=employer, hired=date(2023, 6, 1))

    assert cents(result, "seniority") == {"seniority": paid}


def test_the_steps_go_on_with_a_new_contractor() -> None:
    """Art. 3 c. 4, p. 134: with the new firm from January, in the trade from 2023."""
    since = SeniorityFact.since(date(2023, 6, 1), SenioritySource.EMPLOYER_RECORDS)
    result = run_tlc(
        4,
        level="CRM-B2",
        employer=_CRM,
        hired=date(2026, 1, 1),
        employment={"seniority": since},
    )

    assert cents(result, "seniority") == {"seniority": "23.24"}


def test_an_apprentice_bound_for_the_third_level() -> None:
    """Art. 20 c. 12, p. 33: "inizialmente inquadrati al secondo livello"."""
    contract = {"contract_type": Apprentice(months_elapsed=0)}
    result = run_tlc(4, level="CRM-B2", employer=_CRM, employment=contract)

    assert _pay(result) == Decimal("1524.96")


@pytest.mark.parametrize(
    ("before", "paid"),
    [(0, "25.78"), (4, "26.11"), (5, "26.45")],
    ids=["below", "straddles", "above"],
)
def test_two_supplementary_hours(before: int, paid: str) -> None:
    """CRM Art. 2 p. 132: 'nei limiti del 25% dell'orario settimanale'.

    At 20 hours/week the threshold is five hours. Two more hours cost
    1938.73 / 173 times 2.30, 2.33 or 2.36, depending on the split.
    """
    event = OvertimeEvent(
        date(2026, 4, 9),
        Decimal(2),
        kind=OvertimeKind.SUPPLEMENTARY,
        hourly_rate=Decimal("1938.73") / 173,
        weekly_supplementary_hours_before=Decimal(before),
    )
    hours = {
        "weekly_hours": WeeklyHours(Decimal(20)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
    }
    result = run_tlc(
        4, level="CRM-C1", employer=_CRM, employment=hours, events=(event,)
    )

    assert events_pay(result) == [paid]


def _special() -> TimeSupplements:
    work = bundled_repository().load_ccnl("telecomunicazioni-asstel").work_rules
    assert work is not None
    special = work.subsector_rules["crm_bpo"].time_supplements
    assert special is not None
    return special


def test_the_hours_of_a_flexible_week_are_not_paid_at_once() -> None:
    """P. 130: "non daranno luogo a compensi [...] sino a concorrenza"."""
    rates = {
        b.code: b.rate.value_at(_DAY)
        for b in _special().overtime_bands
        if WorkKind.PLURISETTIMANALE in b.applies_to_kinds
    }

    assert rates == {"OT_PLURI": Decimal(0), "OT_FUNZIONI_DIRETTIVE": Decimal(0)}


def test_the_certified_residual_flexible_hours_are_paid() -> None:
    """CRM Art. 1 B.2 p. 131: hours left after the second four-month period.

    Eight April C1 hours: 8 x (1938.73 + 15% x 1898.73) / 173 = EUR 102.82.
    The declared multiplier applies 15% to TEM, not to the EUR 40 ERS.
    """
    tem, ordinary = Decimal("1898.73"), Decimal("1938.73")
    event = OvertimeEvent(
        date(2026, 4, 30),
        Decimal(8),
        kind=OvertimeKind.MULTIWEEK,
        hourly_rate=ordinary / 173,
        multiplier=1 + Decimal("0.15") * tem / ordinary,
    )
    result = run_tlc(4, level="CRM-C1", employer=_CRM, events=(event,))
    assert events_pay(result) == ["102.82"]


def _rates(rules: TimeSupplements) -> dict[str, tuple[object, ...]]:
    bands: dict[str, tuple[object, ...]] = {
        b.code: (b.rate.value_at(_DAY), b.premium_base, b.applies_to_kinds)
        for b in rules.overtime_bands
    }
    supplements: dict[str, tuple[object, ...]] = {
        b.code: (b.rate.value_at(_DAY), b.base, b.work, b.service)
        for b in rules.supplement_bands
    }
    return bands | supplements


def test_the_premiums_are_those_of_the_general_part() -> None:
    """P. 130: "si rinvia alle norme di carattere generale", but for two bands.

    The supplementary hour has the 15% of p. 132 in place of 20%; the 15% past 45
    hours a week is not there, the special part having flexible hours of its own.
    """
    work = bundled_repository().load_ccnl("telecomunicazioni-asstel").work_rules
    assert work is not None
    assert work.time_supplements is not None
    special = _special()
    own, shared = _rates(special), _rates(work.time_supplements)

    assert own.pop("OT_SUPPLEMENTARE")[0] == Decimal("0.15")
    assert shared.pop("OT_SUPPLEMENTARE")[0] == Decimal("0.20")
    assert shared.pop("OT_PLURI_OLTRE_45")[0] == Decimal("0.15")
    assert own == shared
    assert special.overtime_bank_share == work.time_supplements.overtime_bank_share
    assert special.supplementary_excess is not None
    assert special.supplementary_excess.weekly
    assert special.supplementary_excess.share == Decimal("0.25")
    assert special.supplementary_excess.rate.value_at(_DAY) == Decimal("0.18")


@pytest.mark.parametrize(
    ("cause", "paid", "owed"),
    [
        (TerminationCause.DISMISSAL, ["1050.15"], []),
        (TerminationCause.RESIGNATION, [], ["210.03 for 3 unworked days"]),
    ],
    ids=["dismissal", "resignation"],
)
def test_the_notice_on_a_change_of_contractor(
    cause: TerminationCause, paid: list[str], owed: list[str]
) -> None:
    """15 and 3 days of 1,938.73 with its thirteenth share, 2,100.29 over 30.

    The employer pays his; what the worker owes is stated by the run, which asks
    for the pay it may be withheld from.
    """
    day = date(2026, 6, 15)
    period = EmploymentPeriod(date(2015, 1, 1), day, cause, just_cause=False)
    result = run_tlc(
        6,
        level="CRM-C1",
        employer=_CRM,
        employment={"roles": frozenset({"cambio_appalto"})},
        period=period,
        events=(NoticeIndemnityEvent(received_on=day),),
    )

    asked = [str(i) for i in result.issues if i.code == "notice_owed_by_worker"]
    assert events_pay(result) == paid
    assert [o in a for o, a in zip(owed, asked, strict=True)] == [True] * len(owed)


def test_the_step_of_december_2027() -> None:
    """P. 156: 1,983.73 at the 5th level."""
    result = run_tlc(12, year=2027, level="CRM-C1", employer=_CRM)

    assert cents(result, "base_salary") == {"base_salary": "1983.73"}
