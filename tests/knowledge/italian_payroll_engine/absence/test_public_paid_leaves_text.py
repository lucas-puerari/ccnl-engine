"""The leaves the other public employers pay themselves, by hand from the texts.

Page of the PDF and article of each clause; Comparto Sanità has its own file.

- Funzioni Centrali: CCNL 27.1.2025 art. 23 cc. 2-4 (p. 37), the same in CCNL
  6.8.2026 art. 26 (pp. 35-36); CCNL 9.5.2022 art. 27 c. 3 (p. 35, violence) and
  art. 28 c. 8 (p. 37, hours); CCNL 12.2.2018 art. 33 c. 1 (p. 37, L. 104).
- Funzioni Locali: CCNL 23.2.2026 art. 35 cc. 2-4 (pp. 48-49), the same in CCNL
  28.10.2026 art. 29 (pp. 37-38); CCNL 16.11.2022 art. 43 c. 3 (p. 52, violence)
  and art. 45 c. 8 (p. 56, hours).
- Istruzione e Ricerca, CCNL 18.1.2024: school art. 34 cc. 2-4 (pp. 54-55) and
  art. 68 (p. 86); university art. 102 (pp. 121-122), art. 99 (p. 118) and CCNL
  16.10.2008 art. 31 (p. 25); research art. 132 (p. 158) and art. 129 (p. 155);
  AFAM art. 150 (p. 181) and art. 169 (p. 200).  Violence, for all of them, art.
  17 cc. 1 and 3 (p. 28): 120 working days in place of the 90 of the law.
- Tecnologi of the universities: the sequenza of 24.2.2026 art. 2 (p. 4) gives
  them the "trattamento giuridico" of the university staff.
- Area Funzioni Centrali: CCNL 16.11.2023 (pp. 23-25).
- Area Funzioni Locali: CCNL 23.2.2026 art. 12 (pp. 22-23), CCNL 16.7.2024 art.
  18 (p. 26).
- Area Istruzione e Ricerca: CCNL 7.8.2024 arts. 14-15 (pp. 20-21).
- Area Sanità: CCNL 23.1.2024 arts. 35, 36, 41 (pp. 60, 61, 69-70).
- Forze di polizia: D.P.R. 39/2018 art. 8 c. 7, "il trattamento economico
  ordinario nella misura intera", and D.P.R. 57/2022 art. 25 c. 3 (p. 43).

L. 104/1992 art. 33 c. 3: "tre giorni di permesso mensile retribuito".

Every clause pays the first thirty days of parental leave whole.  The five days
after them keep 80% (D.Lgs. 151/2001 art. 34): a month of 1,834.56 loses 1,834.56
/ 30 x 5 = 305.76 less 244.61.  The pension is on the 1,773.41 left, the credit
fund (0.35%) on the whole month.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    ExtraordinaryLeaveEvent,
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    LeaveHours,
    MaternityLeaveEvent,
    NursingRestEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.absence.public_paid_leave_cases import (
    ALL_POSTS,
    POLICE,
    POSTS,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

_BORN = date(2025, 6, 1)
_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))


def _parental(paid_whole: int) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        _WEEK[0],
        _WEEK[-1],
        _BORN,
        ParentalLeaveTaken(paid_whole, paid_whole, 0),
        protection_ended_on=date(2025, 9, 1),
        topped_up_days_before=paid_whole,
    )


def _child(paid_before: int) -> AbsenceEvent:
    return AbsenceEvent(
        _WEEK[0],
        Decimal(36),
        end_date=_WEEK[-1],
        working_days=5,
        no_pay_due=False,
        suspends_accrual=False,
        reason="child_sickness",
        child_born_on=_BORN,
        child_paid_days_before=paid_before,
    )


def _violence(days_before: int) -> GenderViolenceLeaveEvent:
    return GenderViolenceLeaveEvent(days=_WEEK, days_taken_before=Decimal(days_before))


_BY_LAW = {
    "maternity": MaternityLeaveEvent(date(2026, 3, 1), date(2026, 3, 31)),
    "paternity": PaternityLeaveEvent(_WEEK),
    "violence": _violence(0),
    "law-104": DisabilityPermitEvent(_WEEK[:3]),
    "law-104-by-the-hour": DisabilityPermitEvent(
        (), hours=(LeaveHours(_WEEK[0], Decimal(3)),)
    ),
    "nursing-rests": NursingRestEvent(
        tuple(LeaveHours(day, Decimal(2)) for day in _WEEK), _BORN
    ),
}
_BY_CLAUSE = {
    "parental": _parental(25),
    # Six hours are a day in the comparti; AFAM and the dirigenza set no number.
    "parental-by-the-hour": HourlyParentalLeaveEvent(
        tuple(LeaveHours(day, Decimal(3)) for day in _WEEK[:2]),
        _BORN,
        ParentalLeaveTaken(25, 25, 0),
        Decimal(6),
        protection_ended_on=date(2025, 9, 1),
        topped_up_days_before=Decimal(25),
        local_hourly_agreement=False,
    ),
    "child-sickness": _child(25),
}
_WHOLE = [
    *((ccnl, name, event) for ccnl in ALL_POSTS for name, event in _BY_LAW.items()),
    *((ccnl, name, event) for ccnl in POSTS for name, event in _BY_CLAUSE.items()),
]


def _run(ccnl: str, *events: WorkEvent) -> PeriodResult:
    post = ALL_POSTS[ccnl]
    # Sequence Art. 6 c. 3: the six-year position reached in 2025 is paid
    # from January 2026, not from the month six years are reached.
    if ccnl == "universita-tecnologi-aran":
        return commercio_run(
            *events,
            ccnl_id=ccnl,
            level_code=post.level,
            category=post.category,
            month=3,
            employment_period=EmploymentPeriod(date(2019, 1, 1)),
        )
    return commercio_run(
        *events, ccnl_id=ccnl, level_code=post.level, category=post.category, month=3
    )


def _lost(result: PeriodResult) -> Decimal:
    """Return the pay of the month the leave takes off.

    Returns:
        The deductions of the days less what is paid for them.
    """
    signs = {"absence_deduction": 1, "absence_integration_item": -1}
    lost = (signs.get(item.kind, 0) * item.amount for item in result.pay_items)
    return sum(lost, Decimal(0))


def _contributions(result: PeriodResult) -> dict[str, Decimal]:
    parts = result.contribution_breakdown.components
    return {part.name: part.amount for part in parts}


def _tfr(result: PeriodResult) -> Decimal:
    (share,) = (i.amount for i in result.pay_items if i.kind == "tfr_accrual_item")
    return share


def _blockers(ccnl: str, result: PeriodResult) -> set[str]:
    """Return what blocks the run because of its leave.

    Returns:
        The details of the blockers a month of work does not have.
    """
    found, worked = (
        {b.detail for b in r.assurance.blockers} for r in (result, _run(ccnl))
    )
    return found - worked


@pytest.mark.parametrize(
    ("ccnl", "event"),
    [(ccnl, event) for ccnl, _, event in _WHOLE],
    ids=[f"{ccnl}-{name}" for ccnl, name, _ in _WHOLE],
)
def test_a_leave_paid_whole_leaves_the_month_as_it_was(
    ccnl: str, event: WorkEvent
) -> None:
    """The administration pays the days: no indemnity, every contribution."""
    worked, result = _run(ccnl), _run(ccnl, event)

    assert gross_before_public_tfr(worked) == Decimal(ALL_POSTS[ccnl].month)
    assert _lost(result) == 0
    assert result.period_net == worked.period_net
    assert result.contribution_breakdown == worked.contribution_breakdown
    assert result.period_employer_cost == worked.period_employer_cost
    assert _blockers(ccnl, result) == set()


@pytest.mark.parametrize("ccnl", POSTS, ids=list(POSTS))
def test_the_thirty_first_day_of_parental_leave(ccnl: str) -> None:
    """The pension follows cash; credit and end-of-service pay stay virtual.

    In the university example, 2,132.25 x .80 x .025 gives 42.65 even
    after reducing the five days' cash pay.
    """
    post, result, regular = POSTS[ccnl], _run(ccnl, _parental(30)), _run(ccnl)
    found, worked = _contributions(result), _contributions(regular)

    assert _lost(result) == Decimal(post.later)
    assert found["ivs_employee"] == Decimal(post.pension)
    assert found["ivs_employer"] == Decimal(post.ente)
    assert found["credit_employee"] == worked["credit_employee"]
    assert _tfr(result) == _tfr(regular)
    assert found.get("tfr_employer") == worked.get("tfr_employer")
    assert found.get("tfr_only_employer") == worked.get("tfr_only_employer")
    # Reduced cash does not lower the full virtual common base.
    reduction = gross_before_public_tfr(result) - result.period_gross
    assert reduction == gross_before_public_tfr(regular) - regular.period_gross
    if ccnl == "universita-aran":
        assert reduction == Decimal("42.65")


@pytest.mark.parametrize("ccnl", POSTS, ids=list(POSTS))
def test_the_thirty_first_day_of_the_sickness_of_the_child(ccnl: str) -> None:
    """No pay: central administration common pay is 1,834.56 - 305.76.

    At school, common pay is (2,310.69 - 205.00) x 25/30 = 1,754.74.
    Its reduction is 35.09 (80% x 2.50%), and the employer pays 134.76
    (80% x 9.60%) plus 11.81 on the surviving RPD (170.92 x 6.91%).
    """
    post, result = POSTS[ccnl], _run(ccnl, _child(30))
    found, worked = _contributions(result), _contributions(_run(ccnl))

    assert _lost(result) == Decimal(post.five)
    assert found["ivs_employee"] == Decimal(post.left)
    assert found["credit_employee"] == worked["credit_employee"]
    if ccnl == "enti-ricerca-aran":
        assert _tfr(result) == Decimal(post.tfr)
    else:
        common = Decimal(post.month) - Decimal(post.five)
        if ccnl.startswith("dirigenza-sanitaria-"):
            # Only the table and renewal advance of the two posts are relevant.
            common = (Decimal("3846.60") + Decimal("38.47")) * 21 / 26
        if ccnl == "funzioni-locali-aran":
            # The compartment allowance, 32.06, is out of the base (CCNL
            # 22 January 2004 art. 33 c. 3): the tabellare alone.
            common = Decimal("2019.63") * 21 / 26
        if ccnl == "istruzione-ricerca-aran":
            common = Decimal("2105.69") * 25 / 30
            assert found["tfr_employer"] == Decimal("134.76")
            assert found["tfr_only_employer"] == Decimal("11.81")
        expected = (common * Decimal("0.80") * Decimal("0.025")).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        assert _tfr(result) == 0
        assert gross_before_public_tfr(result) - result.period_gross == expected


#: The agreements that print the pay of a day: Funzioni Centrali art. 29 c. 4,
#: Funzioni Locali art. 74 c. 4, Area Sanità art. 59 c. 3.
_DAY_STATED = {
    "funzioni-centrali-aran",
    "funzioni-locali-aran",
    "dirigenza-sanitaria-area-sanita-aran",
    "dirigenza-sanitaria-medico-veterinaria-aran",
}


@pytest.mark.parametrize("ccnl", POSTS, ids=list(POSTS))
def test_a_day_the_agreement_does_not_price_has_a_notice(ccnl: str) -> None:
    """Days that lose pay say the quota is a reading; days paid whole do not."""
    whole, reduced, unpaid = (
        [i for i in _run(ccnl, e).issues if i.code == "public_leave_day_unsettled"]
        for e in (_parental(25), _parental(30), _child(30))
    )

    assert whole == []
    assert not any(issue.blocks for issue in (*reduced, *unpaid))
    count = 0 if ccnl in _DAY_STATED else 1
    assert (len(reduced), len(unpaid)) == (count, count)


def test_a_day_of_the_police_is_a_thirtieth() -> None:
    """D.P.R. 737/1981 art. 4, "trentesimi di una mensilità": 1,801.53 / 30 x 5.

    The police have no clause on a day without pay, so the leave has the notice.
    """
    leave = ExtraordinaryLeaveEvent(
        _WEEK[0], _WEEK[-1], last_fixed_pay=Decimal("1801.53")
    )

    result = _run(POLICE, leave)

    (off,) = (i for i in result.pay_items if i.kind == "absence_deduction")
    assert off.amount == Decimal("300.26")
    assert [i.code for i in result.issues if i.capability == "extraordinary_leave"] == [
        "public_leave_day_unsettled"
    ]


@pytest.mark.census("istruzione-ricerca-aran")
@pytest.mark.parametrize("name", ["law-104", "law-104-by-the-hour"])
def test_the_permits_of_the_school_staff_who_do_not_teach(name: str) -> None:
    """Art. 68 c. 1 (p. 86) gives the hours to the ATA staff alone."""
    worked, result = (
        commercio_run(
            *events,
            ccnl_id="istruzione-ricerca-aran",
            level_code="ASSISTENTE",
            category=WorkerCategory.IMPIEGATO,
            month=3,
        )
        for events in ((), (_BY_LAW[name],))
    )

    assert _lost(result) == 0
    assert result.period_net == worked.period_net
    assert result.contribution_breakdown == worked.contribution_breakdown


@pytest.mark.parametrize("ccnl", ALL_POSTS, ids=list(ALL_POSTS))
def test_the_violence_leave_lasts_the_days_of_the_agreement(ccnl: str) -> None:
    """The last day is paid whole, the next is refused."""
    last = ALL_POSTS[ccnl].violence - len(_WEEK)

    assert _lost(_run(ccnl, _violence(last))) == 0
    with pytest.raises(InvalidInputError, match=f"past the {ALL_POSTS[ccnl].violence}"):
        _run(ccnl, _violence(last + 1))


@pytest.mark.parametrize(
    "event",
    [_parental(0), _child(0)],
    ids=[f"{POLICE}-parental", f"{POLICE}-child-sickness"],
)
def test_two_leaves_of_the_police_have_no_rule_yet(event: WorkEvent) -> None:
    """D.P.R. 39/2018 art. 8 cc. 1 and 3 count and pay them another way.

    Up to 45 days are extraordinary leave, the first of each period at two
    thirds (D.P.R. 3/1957 art. 40), or the worker chooses the 30% of the law;
    the sickness of a child has five working days a year.
    """
    result = _run(POLICE, event)

    assert _lost(result) == 0
    assert _blockers(POLICE, result) == {"public_leave_clause_unread"}
    assert result.assurance.payability.value == "not_payable"


@pytest.mark.parametrize("ccnl", ["funzioni-centrali-aran", "funzioni-locali-aran"])
def test_six_hours_are_a_day_since_the_agreements_of_2022(ccnl: str) -> None:
    """Seven hours are one day and a sixth, not a day of the working week."""
    leave = HourlyParentalLeaveEvent(
        (LeaveHours(_WEEK[0], Decimal(7)),),
        _BORN,
        ParentalLeaveTaken(0, 0, 0),
        Decimal("7.2"),
    )

    with pytest.raises(InvalidInputError, match="whole days of leave of 6 hours"):
        _run(ccnl, leave)
