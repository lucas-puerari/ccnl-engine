"""Autoferrotranvieri: passages, part time, shifts, leaves, notice and deductions.

Accordo of 28 November 2015 (CNEL deposit 1567, signed): art. 20 (part time, pp.
34-36), art. 33 c. 2 (sick child, p. 52), art. 34 (damages, p. 53), table of 19
September 2005 (pp. 72-76).  The other clauses are in typed transcriptions of
the CNEL archive, without pages: art. 2 lett. C and Allegato A of 27 November
2000 (728), arts. 4 and 5 of 14 December 2004 (734), 4 April 2001 (731) and 10
October 2001 (732), the Testo unico of 1976 (735).

Parametro 175 in September 2026 with three scatti: 2,046.12 a month.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    DisciplinaryFineEvent,
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    InsuredPermitKind,
    LeaveHours,
    NoticeIndemnityEvent,
    OvertimeEvent,
    OvertimeKind,
    ParentalLeaveTaken,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import (
    DamageClaim,
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    PersonalWithholding,
    PersonalWithholdingKind,
    TerminationCause,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.autoferro_cases import paid, run

pytestmark = pytest.mark.census("autoferrotranvieri-internavigatori")

_DAY = date(2026, 9, 3)
_END = date(2026, 9, 30)
_OPERAIO, _CLERK = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


@pytest.mark.parametrize(
    ("level", "category", "months", "to"),
    [
        ("140", _OPERAIO, 96, ["158"]),
        ("140", _OPERAIO, 72, ["160"]),
        ("140", _CLERK, 72, ["155"]),
        ("139", _OPERAIO, 72, ["143"]),
        ("139", _OPERAIO, 48, ["145"]),
        ("145", _OPERAIO, 60, ["158"]),
        ("158", _OPERAIO, 96, ["165", "175"]),
        ("175", _OPERAIO, 60, ["183"]),
        ("153", _OPERAIO, 96, ["165"]),
        ("165", _OPERAIO, 96, ["183"]),
        ("183", _OPERAIO, 60, ["190"]),
        ("123", _OPERAIO, 96, ["130"]),
        ("130", _OPERAIO, 48, ["139"]),
        ("129", _OPERAIO, 108, ["145"]),
    ],
    ids=[
        "driver-8-years",
        "maintenance-6-years",
        "office-6-years",
        "station-6-years",
        "funicular-4-years",
        "funicular-8-years",
        "driver-and-conductor-16-years",
        "driver-21-years",
        "train-driver-8-years",
        "train-driver-16-years",
        "train-driver-21-years",
        "port-cableway-8-years",
        "port-cableway-12-years",
        "venice-9-years",
    ],
)
def test_the_passages_of_parametro(
    level: str, category: WorkerCategory, months: int, to: list[str]
) -> None:
    """Art. 2 lett. C of 2000 as changed by art. 4 of 2004.

    A driver goes 140, 158, 175, 183 after 8, 16 and 21 years; a train driver
    153, 165, 183, 190; a train conductor 140, 158, 165; maintenance 140 to 160,
    offices 140 to 155 and stations 139 to 143 after six; a port cableway
    operator 123, 130, 139 after 8 and 12.  The run warns in the month the wait
    ends and not in the one before.
    """
    years, rest = divmod(months, 12)
    hired = date(2026 - years, 9 - rest, 1)

    def reached(month: int) -> list[str]:
        result = run(
            level=level,
            category=category,
            month=month,
            period=EmploymentPeriod(hired),
        )
        return sorted(
            issue.message.split(" to level ")[1][:3]
            for issue in result.issues
            if issue.code == "level_passage_reached"
        )

    assert sorted(set(reached(9)) - set(reached(8))) == to


@pytest.mark.parametrize(
    ("roles", "since", "amounts"),
    [
        (frozenset({"assegno_perequativo"}), date(2022, 9, 1), ["18.00"]),
        (frozenset({"assegno_perequativo"}), date(2022, 11, 1), []),
        (frozenset(), date(2022, 9, 1), []),
    ],
    ids=["four-years", "under-four-years", "other-jobs"],
)
@pytest.mark.parametrize("level", ["140", "153"])
def test_the_assegno_perequativo(
    level: str, roles: frozenset[str], since: date, amounts: list[str]
) -> None:
    """Art. 5 of 2004: 18 euro a month after four years at the entry parametro."""
    result = run(level=level, roles=roles, level_started_on=since)

    assert paid(result, "PEREQUATIVO") == [Decimal(a) for a in amounts]


@pytest.mark.parametrize(
    ("contract", "amounts"),
    [(Permanent(), ["12.00", "1.20"]), (FixedTerm(planned_months=12), [])],
    ids=["permanent", "fixed-term"],
)
def test_the_health_fund(contract: Permanent | FixedTerm, amounts: list[str]) -> None:
    """Accordo of 10 May 2022, p. 2: 144 euro a year, "in forza a tempo indeterminato".

    12.00 a month and the 10% of solidarity contribution, both of the employer.
    """
    result = run(contract_type=contract)

    assert paid(result, "tpl_salute") == [Decimal(a) for a in amounts]


@pytest.mark.parametrize(
    ("kind", "before", "amount"),
    [
        (OvertimeKind.SUPPLEMENTARY, Decimal(0), "134.66"),
        (OvertimeKind.SUPPLEMENTARY, Decimal(205), "134.66"),
        (OvertimeKind.ELASTIC_PLACEMENT, None, "6.12"),
        (OvertimeKind.ELASTIC_INCREASE, None, "128.54"),
    ],
    ids=["supplementary", "past-20-per-cent", "moved-hours", "added-hours"],
)
def test_ten_hours_of_a_part_time_worker(
    kind: OvertimeKind, before: Decimal | None, amount: str
) -> None:
    """20 hours of 39; the hour is 2,046.12 x 14 / 12 / 195 = 12.2418.

    Supplementary hours at 110%: 134.66 (without the twelfths of the 13th and
    14th, the other reading, 115.42); the overtime premium past 20% of the
    yearly hours is 10% too.  Elastic clauses add 5%: 6.12 on hours only moved,
    128.54 with the pay of hours added.
    """
    event = OvertimeEvent(
        _DAY, hours=Decimal(10), kind=kind, supplementary_hours_before=before
    )
    result = run(
        event,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(39)),
    )

    assert paid(result, "_evt0") == [Decimal(amount)]


def test_the_shift_and_the_sunday_allowance() -> None:
    """Testo unico, Titolo IX: 1,000 lire a shift day, 11,250 a Sunday worked.

    22 x 0.52 = 11.44 and 4 x 5.81 = 23.24.
    """
    result = run(
        roles=frozenset({"turni_avvicendati", "lavoro_domenicale"}),
        facts=PeriodFacts(
            events=(),
            presence_days=22,
            qualifying_presence_days={"INDENNITA_DOMENICALE": Decimal(4)},
        ),
    )

    assert paid(result, "INDENNITA_TURNO") == [Decimal("11.44")]
    assert paid(result, "INDENNITA_DOMENICALE") == [Decimal("23.24")]


def test_two_days_with_a_sick_child_are_paid() -> None:
    """Art. 33 c. 2 (p. 52): ten whole days "retribuite": nothing is taken off."""
    event = AbsenceEvent(
        _DAY,
        hours=Decimal(13),
        end_date=date(2026, 9, 4),
        working_days=2,
        reason="child_sickness",
    )

    assert sum(paid(run(event), "_evt0"), Decimal(0)) == Decimal(0)


def test_the_right_to_study_hours_are_paid() -> None:
    """Art. 53 of 1976: 150 hours in three years; eight of them change no pay."""
    event = StudyPermitEvent(
        _DAY,
        kind=StudyPermitKind.RIGHT_TO_STUDY,
        hours=Decimal(8),
        hours_taken_before=Decimal(0),
    )

    assert run(event).period_gross == run().period_gross


@pytest.mark.parametrize(
    ("category", "inps"),
    [(_OPERAIO, "550.88"), (_CLERK, "0")],
    ids=["operaio", "clerk"],
)
def test_marriage_leave_keeps_the_whole_pay(
    category: WorkerCategory, inps: str
) -> None:
    """Art. 52 of 1976: 15 days "con decorrenza della retribuzione".

    INPS pays an operaio seven of them, 2,046.12 / 26 x 7 = 550.88, in place
    of the same pay.
    """
    days = tuple(date(2026, 9, 7) + timedelta(days=n) for n in range(15))
    result = run(
        DisabilityPermitEvent(days, kind=InsuredPermitKind.MARRIAGE), category=category
    )

    assert sum(paid(result, "_evt0_inps"), Decimal(0)) == Decimal(inps)
    assert sum(paid(result, "_evt0_abs"), Decimal(0)) == Decimal(inps)
    assert result.paid_gross == run(category=category).paid_gross


@pytest.mark.parametrize(
    ("hired", "amount"),
    [
        (date(2023, 9, 1), "3131.43"),
        (date(2019, 9, 1), "4283.23"),
        (date(2014, 9, 1), "5556.51"),
    ],
    ids=["45-days", "60-days", "75-days"],
)
def test_the_notice_of_the_auxiliary_staff(hired: date, amount: str) -> None:
    """Allegato A of 2000, art. 13, area 3: 45, 60 and 75 days at parametro 151.

    Up to five, up to ten and past ten years, with the twelfths of the 13th and
    14th: (1,766.25 + 23.14) x 14 / 12 x 1.5 = 3,131.43 with one scatto,
    (1,766.25 + 69.42) x 14 / 12 x 2 = 4,283.23 with three and (1,766.25 +
    138.84) x 14 / 12 x 2.5 = 5,556.51 with six.
    """
    period = EmploymentPeriod(hired, _END, TerminationCause.DISMISSAL, just_cause=False)
    result = run(NoticeIndemnityEvent(_END), level="151", period=period)

    assert paid(result, "_evt0") == [Decimal(amount)]


def test_a_damage_is_withheld_at_five_per_cent() -> None:
    """Art. 34 lett. A (p. 53): 2,000 euro, 5% of 1,965.57 = 98.28 this month."""
    damage = PersonalWithholding(
        "bus_damage",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 9, 1),
        date(2026, 9, 1),
        Decimal(2000),
        damage=DamageClaim(),
    )
    result = run(personal_withholdings=(damage,))

    assert [
        d.amount
        for d in result.decisions
        if d.capability == "personal_withholdings" and d.reason_code == "withheld"
    ] == [Decimal("98.28")]


@pytest.mark.parametrize(("asked", "withheld"), [("60", "37.65"), ("20", "20")])
def test_a_fine_is_at_most_four_hours(asked: str, withheld: str) -> None:
    """Allegato A of 2000, art. 14: 1,835.67 / 195 x 4 = 37.65 at parametro 151."""
    result = run(DisciplinaryFineEvent(_DAY, Decimal(asked)), level="151")

    assert paid(result, "disciplinary_fine") == [Decimal(withheld)]


@pytest.mark.parametrize("level", ["100", "110", "116", "121"])
def test_the_generic_jobs_are_operai(level: str) -> None:
    """Table of 19 September 2005, p. 76: all the profiles of area 4 are operai."""
    stated, silent = run(level=level), run(level=level, category=None)

    assert silent.period_net == stated.period_net
    assert "employer_rate_category_assumed" not in {i.code for i in silent.issues}


@pytest.mark.parametrize(
    "blocks", [("3.25", "3.25"), ("4.5", "2")], ids=["half-days", "by-the-hour"]
)
def test_parental_leave_by_the_hour(blocks: tuple[str, str]) -> None:
    """Art. 33 c. 3 (p. 52): the daily pay over the hours of the day, 6.5.

    Multiples of an hour, at least two.  Hours that make a day take off a
    thirtieth of 2,046.12, 68.20; INPS pays 30% of 2,046.12 x 14 / 12 / 30,
    23.87.
    """
    event = HourlyParentalLeaveEvent(
        tuple(
            LeaveHours(_DAY + timedelta(days=n), Decimal(hours))
            for n, hours in enumerate(blocks)
        ),
        date(2022, 1, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal("6.5"),
        parental_base_pay=InpsSicknessBase(Decimal("2046.12"), Decimal(0)),
        local_hourly_agreement=False,
    )
    result = run(event)

    assert paid(result, "_evt0_abs") == [Decimal("68.20")]
    assert paid(result, "_evt0_inps") == [Decimal("23.87")]
