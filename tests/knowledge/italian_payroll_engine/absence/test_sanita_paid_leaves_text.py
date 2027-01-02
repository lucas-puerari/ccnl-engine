"""Comparto Sanità: the leaves the ente pays itself, by hand from the texts.

CCNL 27.10.2025 (pages of the PDF), whose art. 59 c. 3 (p. 87) divides the
monthly pay by 26:

- Art. 39 c. 1 (p. 57): three days a month, or eighteen hours, of L. 104/1992.
- Art. 44 c. 2 (p. 64): "l'intera retribuzione" for maternity and paternity.
- Art. 44 c. 3 (p. 64): the first thirty days of parental leave of the two
  parents together "sono retribuiti per intero".
- Art. 44 c. 4 (p. 64): thirty days a year of the sickness of a child "fino al
  terzo anno di vita del bambino".

CCNL 2.11.2022 art. 53 c. 3 (p. 77): the leave of the victims of violence is
paid as the maternity.

Art. 44 c. 2 pays the leave "con esclusione [...] delle indennità per prestazioni
disagiate, pericolose o dannose per la salute": the radiological risk allowance,
103.29 a month (CCNL 2.11.2022 art. 109, p. 152), which makes 2,401.50.

A nurse of 2,298.21 a month.  Five days are 2,298.21 / 26 x 5 = 441.95.  Of the
month the ente withholds 8.85% for the pension, 0.35% for the credit fund and,
in the TFS, 2.50% on 80%; it pays 23.80% and, in the TFS, 3.60% on 80%.  A leave
paid whole changes none of them: 203.39 + 8.04 + 45.96 = 257.39.

The daily rests of the first year are hours of work for the pay (D.Lgs. 151/2001
art. 39 c. 2).  The last pay of the extraordinary leave holds the rateo of the
thirteenth (INPS messaggio 30/2024, on the view of the Ministry of Economy).

After the thirty days art. 34 D.Lgs. 151/2001 gives 80% for two months and 30%
for the others.  The pension follows the pay, the TFS stays on the whole pay
(INPS messaggio 2968/2020), the credit fund too (circ. 81/2015 par. 1.1).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.permit.inputs import InsuredPermitKind
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    ExtraordinaryLeaveEvent,
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    MaternityLeaveEvent,
    NursingRestEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PublicEndOfService,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("sanita-aran")

_BORN = date(2025, 6, 1)
_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))
_MARCH = (date(2026, 3, 1), date(2026, 3, 31))
_MONTHLY = Decimal("2298.21")


def run(
    *events: WorkEvent,
    regime: PublicEndOfService = PublicEndOfService.TFS,
    role: str = "infermiere",
) -> PeriodResult:
    """Return March 2026 of a nurse in ``regime``, with ``role`` besides.

    Returns:
        The payslip with ``events``.
    """
    return commercio_run(
        *events,
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"infermiere", role}),
        month=3,
        # A pre-2001 permanent hire may still be under TFS.
        employment_period=EmploymentPeriod(date(2000, 1, 1)),
        public_end_of_service=regime,
    )


def _parental(
    paid_whole: int | None, taken: tuple[int, int, int], income: str | None = None
) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        _WEEK[0],
        _WEEK[-1],
        _BORN,
        ParentalLeaveTaken(*taken),
        protection_ended_on=date(2025, 9, 1),
        topped_up_days_before=paid_whole,
        individual_income=None if income is None else Decimal(income),
    )


def _by_the_hour(paid_whole: str, taken: int) -> HourlyParentalLeaveEvent:
    return HourlyParentalLeaveEvent(
        tuple(LeaveHours(day, Decimal("3.6")) for day in _WEEK[:2]),
        _BORN,
        ParentalLeaveTaken(taken, taken, 0),
        Decimal("7.2"),
        protection_ended_on=date(2025, 9, 1),
        topped_up_days_before=Decimal(paid_whole),
    )


def _child(born: date | None, paid_before: int | None) -> AbsenceEvent:
    return AbsenceEvent(
        _WEEK[0],
        Decimal(36),
        end_date=_WEEK[-1],
        working_days=5,
        no_pay_due=False,
        suspends_accrual=False,
        reason="child_sickness",
        child_born_on=born,
        child_paid_days_before=paid_before,
    )


def _extraordinary(
    last_pay: str, days: tuple[date, date] = (_WEEK[0], _WEEK[-1])
) -> ExtraordinaryLeaveEvent:
    return ExtraordinaryLeaveEvent(*days, last_fixed_pay=Decimal(last_pay))


def _lost(result: PeriodResult) -> Decimal:
    """Return the pay of the month the leave takes off.

    Returns:
        The deductions of the days less what is paid for them.
    """
    amounts = {"absence_deduction": Decimal(1), "absence_integration_item": Decimal(-1)}
    return sum(
        (amounts.get(item.kind, Decimal(0)) * item.amount for item in result.pay_items),
        Decimal(0),
    )


def _contributions(result: PeriodResult) -> dict[str, str]:
    parts = result.contribution_breakdown.components
    return {part.name: str(part.amount) for part in parts}


def _blockers(result: PeriodResult) -> set[str]:
    """Return what blocks the run because of its leave.

    Returns:
        The blockers a month of work does not have.
    """
    found, worked = (
        {f"{b.code.value}:{b.detail}" for b in r.assurance.blockers}
        for r in (result, run())
    )
    return found - worked


_WHOLE = {
    "maternity": MaternityLeaveEvent(*_MARCH),
    "paternity": PaternityLeaveEvent(_WEEK),
    "parental-first-days": _parental(0, (0, 0, 0)),
    "parental-to-the-thirtieth-day": _parental(25, (25, 25, 0)),
    "parental-by-the-hour": _by_the_hour("0", 0),
    "nursing-rests": NursingRestEvent(
        tuple(LeaveHours(day, Decimal(2)) for day in _WEEK), _BORN
    ),
    "violence": GenderViolenceLeaveEvent(days=_WEEK),
    "violence-half-day": GenderViolenceLeaveEvent(
        days=(), hours=(LeaveHours(_WEEK[0], Decimal("3.6")),)
    ),
    "law-104": DisabilityPermitEvent(_WEEK[:3]),
    "law-104-by-the-hour": DisabilityPermitEvent(
        (), hours=(LeaveHours(_WEEK[0], Decimal(3)),)
    ),
    "child-sickness": _child(_BORN, 0),
    "child-sickness-to-the-thirtieth-day": _child(_BORN, 25),
}


@pytest.mark.parametrize("event", _WHOLE.values(), ids=_WHOLE)
@pytest.mark.parametrize(
    ("regime", "net"),
    [
        (PublicEndOfService.TFS, "1836.38"),
        (PublicEndOfService.TFR_INPS, "1836.38"),
        (PublicEndOfService.TFR_EMPLOYER, "1867.14"),
    ],
    ids=["tfs", "tfr-inps", "tfr-ente"],
)
def test_a_leave_paid_whole_leaves_the_month_as_it_was(
    event: WorkEvent, regime: PublicEndOfService, net: str
) -> None:
    """Net, contributions, TFR and cost are those of a month of work."""
    worked, result = (run(*events, regime=regime) for events in ((), (event,)))

    assert _lost(result) == 0
    assert result.period_net == Decimal(net)
    assert result.contribution_breakdown == worked.contribution_breakdown
    assert result.period_employer_cost == worked.period_employer_cost
    assert _accrued(result) == _accrued(worked)
    assert _blockers(result) <= {"missing_fact:local_hourly_agreement"}


def _accrued(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == "tfr_accrual_item"]


@pytest.mark.parametrize(
    ("event", "lost", "pension", "ente"),
    [
        # 441.95 x 20% = 88.39; 2,209.82 x 8.85% and x 23.80%.
        (_parental(30, (30, 30, 0)), "88.39", "195.57", "525.94"),
        # Two days of the thirty are left: 441.95 x 3/5 x 20% = 53.03.
        (_parental(28, (28, 28, 0)), "53.03", "198.70", "534.35"),
        # 441.95 x 70% = 309.36 (30% is 132.59).
        (_parental(30, (90, 90, 0)), "309.36", "176.01", "473.35"),
        # Two halves of 7.2 hours: 2,298.21 / 156 x 7.2 = 106.07; 20% of it.
        (_by_the_hour("30", 30), "21.21", "201.51", "541.93"),
    ],
    ids=["day-31", "day-29-to-33", "after-three-months", "by-the-hour"],
)
def test_the_later_days_of_parental_leave(
    event: WorkEvent, lost: str, pension: str, ente: str
) -> None:
    """The pension is on the pay left, the TFS and the credit on the whole."""
    result = run(event)

    assert _lost(result) == Decimal(lost)
    assert _contributions(result) == {
        "ivs_employee": pension,
        "tfs_employee": "45.96",
        "credit_employee": "8.04",
        "ivs_employer": ente,
        "tfs_employer": "66.19",
    }
    assert result.period_employer_cost == (
        _MONTHLY - Decimal(lost) + Decimal(ente) + Decimal("66.19")
    )


@pytest.mark.parametrize(
    ("before", "paid_whole", "more"),
    [
        # 353.56 x 252.80 / 2,298.21 = 38.89 on 252.80 of shift pay.
        ("2551.01", 30, "38.89"),
        # Three days of five: 212.14 of them, 23.34 more.
        ("2551.01", 28, "23.34"),
        ("2551.01", 0, None),
        ("2298.21", 30, None),
        (None, 30, None),
    ],
    ids=["shifts", "three-days", "first-days", "no-shift", "not-stated"],
)
def test_shift_pay_the_reduced_days_may_be_owed(
    before: str | None, paid_whole: int, more: str | None
) -> None:
    """Art. 2 c. 2 D.Lgs. 151/2001 may ask more: a notice, not a blocker."""
    base = None if before is None else InpsSicknessBase(Decimal(before), Decimal(0))
    taken = (paid_whole, paid_whole, 0)

    result = run(replace(_parental(paid_whole, taken), parental_base_pay=base))

    found = [i for i in result.issues if i.code == "public_leave_statutory_floor"]
    assert [f"up to {more} more" in i.message for i in found] == [True] * bool(more)
    assert result.period_net == run(_parental(paid_whole, taken)).period_net
    assert _blockers(result) == set()


def test_hourly_parental_floor_excludes_hours_paid_in_full() -> None:
    """CCNL art. 44 c. 3 pays the first 30 days "per intero"; the rest get 80%.

    Of 7.2h costing 106.07, 1.8h are still within the 30 days. The floor
    under art. 2 c. 2 D.Lgs. 151/2001 concerns the remaining 5.4h:
    106.07 x 5.4 / 7.2 x 80% = 63.64; 63.64 x 100 / 2298.21 = 2.77.
    Pay stays 90.16 (106.07 x 85%), with a loss of 15.91.
    """
    event = _by_the_hour("29.75", 30)
    result = run(
        replace(
            event, parental_base_pay=InpsSicknessBase(Decimal("2398.21"), Decimal(0))
        )
    )

    assert _lost(result) == Decimal("15.91")
    assert result.period_net == run(event).period_net
    (notice,) = [i for i in result.issues if i.code == "public_leave_statutory_floor"]
    assert notice.message.endswith("are owed up to 2.77 more")
    assert not notice.blocks


@pytest.mark.parametrize(
    "event",
    [
        _parental(30, (90, 90, 90), "40000"),
        _child(_BORN, 30),
        _child(date(2023, 3, 2), 0),
    ],
    ids=["parental-past-nine-months", "child-past-thirty-days", "child-of-three"],
)
def test_days_without_pay(event: WorkEvent) -> None:
    """441.95 is lost: only the credit fund stays on the whole pay.

    1,856.26 x 8.85% = 164.28 and x 23.80% = 441.79; 80% of it is 1,485.01.
    """
    result = run(event)

    assert _lost(result) == Decimal("441.95")
    assert _contributions(result) == {
        "ivs_employee": "164.28",
        "tfs_employee": "37.13",
        "credit_employee": "8.04",
        "ivs_employer": "441.79",
        "tfs_employer": "53.46",
    }


@pytest.mark.parametrize(
    ("event", "paid", "expected"),
    [
        # 2,298.21 x 13/12 = 2,489.73 a month; five days 478.78.
        # Pension on 2,298.21 - 441.95 + 478.78 = 2,335.04; TFS on 1,856.26.
        (
            _extraordinary("2298.21"),
            "478.78",
            ("206.65", "37.13", "8.17", "555.74", "53.46"),
        ),
        # 57,836.96 / 1.238 / 12 = 3,893.17 a month at most, of which five days
        # are 3,893.17 / 2,298.21 of 441.95 = 748.66.  Pension on 2,604.92.
        (
            _extraordinary("5000.00"),
            "748.66",
            ("230.54", "37.13", "9.12", "619.97", "53.46"),
        ),
    ],
    ids=["last-pay", "at-the-ceiling"],
)
def test_the_extraordinary_leave_has_no_tfs(
    event: WorkEvent, paid: str, expected: tuple[str, ...]
) -> None:
    """Art. 42 c. 5: pension and credit on what is paid, no TFS on it."""
    result = run(event)

    assert _lost(result) == Decimal("441.95") - Decimal(paid)
    names = (
        "ivs_employee",
        "tfs_employee",
        "credit_employee",
        "ivs_employer",
        "tfs_employer",
    )
    assert _contributions(result) == dict(zip(names, expected, strict=True))


def test_the_extraordinary_leave_never_passes_the_ceiling() -> None:
    """A whole month pays 3,893.17: with 23.80% on it, 57,836.96 a year."""
    result = run(_extraordinary("5000.00", _MARCH))

    paid = _MONTHLY - _lost(result)
    assert paid == Decimal("3893.17")
    assert abs(paid * Decimal("1.238") * 12 - Decimal("57836.96")) < Decimal("0.10")


@pytest.mark.parametrize(
    ("event", "facts"),
    [
        (_parental(None, (0, 0, 0)), {"topped_up_days_before"}),
        (_child(None, None), {"child_born_on", "child_paid_days_before"}),
        (_child(_BORN, None), {"child_paid_days_before"}),
        (_child(None, 0), {"child_born_on"}),
    ],
    ids=["parental", "child", "child-days", "child-birth"],
)
def test_an_unknown_fact_blocks_the_run(event: WorkEvent, facts: set[str]) -> None:
    """The days already paid whole and the age of the child are asked."""
    result = run(event)

    assert _blockers(result) == {f"missing_fact:{fact}" for fact in facts}
    assert result.assurance.payability.value == "not_payable"


def test_hourly_violence_leave_uses_half_of_the_previous_workday() -> None:
    """Art. 53 c. 5, PDF p. 77: a 6-hour February average gives three hours.

    In March, EUR 2,298.21 / 156 x 3 = EUR 44.20. The administration replaces
    the entire deduction; the 3.6 hours of half a standard March day do not apply.
    """
    leave = GenderViolenceLeaveEvent(
        hours=(LeaveHours(_WEEK[0], Decimal(3)),), days_taken_before=Decimal("89.5")
    )
    result = run(leave)
    (decision,) = (
        d for d in result.decisions if d.capability == "gender_violence_leave"
    )

    assert decision.inputs["deduction"] == decision.amount == Decimal("44.20")
    assert _lost(result) == 0


def test_the_violence_leave_lasts_ninety_days() -> None:
    """CCNL 2.11.2022 art. 53 c. 1: the ninetieth is paid, half a day more not."""
    half = (LeaveHours(date(2026, 3, 9), Decimal("3.6")),)

    def leave(before: str, hours: tuple[LeaveHours, ...]) -> GenderViolenceLeaveEvent:
        return GenderViolenceLeaveEvent(_WEEK, hours, days_taken_before=Decimal(before))

    assert _lost(run(leave("84.5", half))) == 0
    with pytest.raises(InvalidInputError, match="past the 90"):
        run(leave("85", half))


@pytest.mark.parametrize(
    ("born", "before", "paid"),
    [(_BORN, 28, 2), (date(2023, 3, 4), 0, 2)],
    ids=["thirty-days", "third-birthday"],
)
def test_a_sickness_of_the_child_paid_in_part_is_split(
    born: date, before: int, paid: int
) -> None:
    """The days past the thirtieth, or the birthday, are an absence apart."""
    with pytest.raises(InvalidInputError, match=f"pays {paid} of the 5 days"):
        run(_child(born, before))


_EXPOSED = "rischio_radiologico"


@pytest.mark.parametrize(
    ("event", "lost"),
    [
        (MaternityLeaveEvent(*_MARCH), "103.29"),
        # 103.29 / 26 x 5.
        (PaternityLeaveEvent(_WEEK), "19.86"),
        (_parental(0, (0, 0, 0)), "19.86"),
        # 103.29 / 156 x 7.2, and x 3.6.
        (_by_the_hour("0", 0), "4.77"),
        (_child(_BORN, 0), "19.86"),
        (GenderViolenceLeaveEvent(days=_WEEK), "19.86"),
        (_WHOLE["violence-half-day"], "2.38"),
    ],
    ids=[
        "maternity-month",
        "paternity",
        "parental-first-days",
        "parental-by-the-hour",
        "child-sickness",
        "violence",
        "violence-half-day",
    ],
)
def test_the_radiological_allowance_is_out_of_the_leave(
    event: WorkEvent, lost: str
) -> None:
    """Art. 44 cc. 2-4, PDF p. 64, and art. 53 c. 3 of 2022, p. 77."""
    result = run(event, role=_EXPOSED)

    assert _lost(result) == Decimal(lost)
    assert _blockers(result) <= {"missing_fact:local_hourly_agreement"}


def test_a_month_of_maternity_is_that_of_a_nurse_without_the_allowance() -> None:
    """Art. 44 c. 2, PDF p. 64: 2,401.50 less 103.29 is 2,298.21.

    The net is not compared: the IRPEF of the month follows the year, in which
    the other months pay the allowance.
    """
    result = run(MaternityLeaveEvent(*_MARCH), role=_EXPOSED)
    plain = run()

    assert result.paid_gross == plain.paid_gross == _MONTHLY
    assert _contributions(result) == _contributions(plain)
    assert result.period_employer_cost == plain.period_employer_cost


@pytest.mark.parametrize(
    ("event", "lost"),
    [
        # 2,401.50 / 26 x 5 x 20%.
        (_parental(30, (30, 30, 0)), "92.36"),
        # Two days lose 103.29 / 26 each, three lose 20% of 2,401.50 / 26.
        (_parental(28, (28, 28, 0)), "63.36"),
        # 2,401.50 / 156 x 7.2 x 20%.
        (_by_the_hour("30", 30), "22.17"),
    ],
    ids=["day-31", "day-29-to-33", "by-the-hour"],
)
def test_the_later_parental_days_keep_their_share_of_the_allowance(
    event: WorkEvent, lost: str
) -> None:
    """Art. 44 c. 3, PDF p. 64: c. 2 is the pay of the first thirty days alone.

    Our reading: the share of art. 34 D.Lgs. 151/2001 is of the whole pay.
    """
    assert _lost(run(event, role=_EXPOSED)) == Decimal(lost)


@pytest.mark.parametrize(
    "event",
    [
        _WHOLE["law-104"],
        _WHOLE["law-104-by-the-hour"],
        DisabilityPermitEvent(_WEEK, kind=InsuredPermitKind.MARRIAGE),
        DisabilityPermitEvent(
            (), (LeaveHours(_WEEK[0], Decimal(3)),), InsuredPermitKind.MEDICAL
        ),
        _WHOLE["nursing-rests"],
    ],
    ids=["law-104", "law-104-by-the-hour", "marriage", "medical", "nursing-rests"],
)
def test_the_other_leaves_pay_the_radiological_allowance(event: WorkEvent) -> None:
    """Art. 39 c. 1, PDF p. 57, and art. 50 c. 4 of 2022, p. 74, leave nothing out."""
    assert _lost(run(event, role=_EXPOSED)) == 0
