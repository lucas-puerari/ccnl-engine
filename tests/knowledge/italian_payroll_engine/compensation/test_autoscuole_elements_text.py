"""Autoscuole UNASCA: cash, dues, Priamo, higher duties, part time, TFR base.

Read on the page images of the CCNL of 28 February 2023.  Level 4 pays a
minimo of 1,057.07, 1,197.07 from 1 November 2026, a contingenza of 442.41
and an EDR of 10.33: 1,509.81 a month, 1509.81 / 170 = 8.881235 an hour.

- Art. 14 (p. 17): 5% of the minimo to who handles cash, 52.85 and 59.85, out
  of the TFR, the 13th, the 14th "e degli altri istituti contrattuali": two
  hours of overtime stay 8.881235 x 2 x 1.15 = 20.43.
- Art. 39 (p. 39): dues of at least 1% of the minimo "più la ex idennità di
  contingenza", withheld monthly: 1499.48 x 1% = 14.99, 1639.48 x 1% = 16.39.
- Art. 35 (p. 36): 1% of the employer "in favore di tutti i lavoratori", 1.50%
  more for a member who pays 1%, on the minimo, contingenza, scatti,
  superminimi and function allowance (Nota informativa of Priamo of 29
  October 2026, PDF p. 18).  Level 4: 14.99; member 22.49 + 14.99 = 37.48.
  Quadro hired in 2018, four scatti: 1577.20 + 452.81 + 25.82 + 95.04 =
  2150.87, so 21.51.  Solidarity 10%: 1.50, 3.75, 2.15.
- Art. 7 c. 2 (pp. 13-14): the difference between the minimi and the
  contingenza.  Level 5 duties from 10 to 20 March 2026, 9 of 22 days:
  (1227.87 + 445.84 - 1499.48) x 9/22 = 71.28.
- Art. 42 (pp. 45-46): 18% on the extra hours of a part time "dalla seconda ora
  settimanale": one hour 8.88, two hours of a week 8.881235 x (1 + 1.18) =
  19.36, the second alone 10.48, both with an earlier hour 20.96.  C. 25
  (p. 47): 15% on the hours added under an elastic clause, 20.43, and on the
  hours moved, 8.881235 x 2 x 0.15 = 2.66.
- Art. 41 c. 16 (p. 44): fixed-term service counts for the seniority "a tutti gli
  effetti": hired on 1 March 2024, one increment of 16.01 in June 2026.
- Art. 28 c. 2 d (p. 32): a suspension of one to ten days without pay.  Ten days
  of level 4: 1509.81 / 22 x 10 = 686.28.
- Art. 28 c. 2 c (p. 32): a fine of at most three hours of pay, 8.881235 x 3 =
  26.64.
- Art. 39 c. 1 (p. 39): eight hours a year paid for union meetings outside the
  working hours, 8.881235 x 8 = 71.05, with no premium.
- Art. 42 c. 14 (p. 46): the clauses apply in proportion to the hours.  A quadro
  of 2012 on 19.5 hours of 39: five scatti 118.80 / 2 = 59.40, function 12.91,
  the element for the 4 November 2.22, cash allowance 1577.20 x 5% / 2 = 39.43.
- Art. 33 c. 8 (p. 35): the TFR counts the minimo, scatti, contingenza, function
  allowance and what is fixed and continuous: 2150.87 + 10.33 = 2161.20.  The
  overtime and the cash allowance stay out.  The elements of 16 and 3 euro a month
  in place of the two funds are fixed and continuous: 1509.81 + 19 = 1528.81.
- Art. 30 (p. 34): an instructor whose licence is withdrawn has no pay for six
  months, or the pay of the level of the other work: level 2, 938.41 + 439.83 +
  10.33 = 1388.57.
- Art. 26 c. 3 (p. 30): three days a month for a disabled relative, those INPS
  pays by law: 1509.81 / 22 = 68.63 a day, 205.89 off the pay and back.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    DisciplinaryFineEvent,
    OvertimeEvent,
    OvertimeKind,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    PensionFundEnrolment,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_HIRED = date(2024, 11, 4)
_CASHIER = frozenset({"cassiere"})
#: Every working day of June 2026, 22 weekdays, with no pay due.
_NO_WORK = AbsenceEvent(
    date(2026, 6, 1),
    Decimal("171.6"),
    end_date=date(2026, 6, 30),
    working_days=22,
    no_pay_due=True,
)
_JUNE = PayrollRun.regular(2026, 6)
_NOVEMBER = PayrollRun.regular(2026, 11)
_NO_FUND = NoPensionFund()
_PERMANENT = Permanent()
_FOURTEENTH = PayrollRun.fourteenth(2026, 6)


def _run(
    *events: WorkEvent,
    level: str = "4",
    hired: date = _HIRED,
    run: PayrollRun = _JUNE,
    roles: frozenset[str] = frozenset(),
    dues_from: date | None = None,
    fund: PensionFundEnrolment | NoPensionFund = _NO_FUND,
    hours: str = "39",
    contract: Permanent | FixedTerm = _PERMANENT,
    funds: frozenset[str] | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, run.month, 30),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code=level,
                contract_type=contract,
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=fund,
                roles=roles,
                union_dues_from=dues_from,
                weekly_hours=WeeklyHours(Decimal(hours)),
                full_time_weekly_hours=WeeklyHours(Decimal(39)),
            ),
            employer=EmployerProfile(headcount=Headcount(10), contractual_funds=funds),
            facts=PeriodFacts(events=events),
        )
    )


def _item(result: PeriodResult, part: str) -> Decimal | None:
    found = [i.amount for i in result.pay_items if part in i.item_id]
    return found[0] if found else None


def _decision(result: PeriodResult, capability: str) -> CalculationDecision:
    (found,) = (d for d in result.decisions if d.capability == capability)
    return found


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("run", "amount"),
    [(_JUNE, "52.85"), (_NOVEMBER, "59.85")],
    ids=["before", "renewal"],
)
def test_the_cash_allowance(run: PayrollRun, amount: str) -> None:
    """5% of the minimo of the month, only to who handles cash."""
    assert _item(_run(run=run, roles=_CASHIER), "IND_CASSA") == Decimal(amount)
    assert _item(_run(run=run), "IND_CASSA") is None


@pytest.mark.census("autoscuole-unasca")
def test_the_cash_allowance_enters_nothing_else() -> None:
    """The overtime, the TFR base and the 14th are those of any worker."""
    result = _run(OvertimeEvent(date(2026, 6, 10), Decimal(2)), roles=_CASHIER)
    fourteenth = _run(run=_FOURTEENTH, roles=_CASHIER)
    assert (
        _item(result, "evt0"),
        _decision(result, "tfr").inputs["base"],
        fourteenth.period_gross,
    ) == (Decimal("20.43"), Decimal("1509.81"), Decimal("1509.81"))


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("run", "amount"),
    [(_JUNE, "14.99"), (_NOVEMBER, "16.39")],
    ids=["before", "renewal"],
)
def test_the_union_dues(run: PayrollRun, amount: str) -> None:
    """1% of the minimo and the contingenza, on the monthly payslips alone."""
    start = date(2026, 1, 1)
    result = _run(run=run, dues_from=start)
    assert _item(result, "union_dues") == Decimal(amount)
    assert _item(_run(run=_FOURTEENTH, dues_from=start), "union_dues") is None


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("level", "hired", "employer", "solidarity"),
    [("4", _HIRED, "14.99", "1.50"), ("Q", date(2018, 1, 4), "21.51", "2.15")],
    ids=["4", "Q"],
)
def test_priamo_owes_one_percent_for_every_worker(
    level: str, hired: date, employer: str, solidarity: str
) -> None:
    """A worker who did not join: the employer alone, on the clause of art. 35."""
    decision = _decision(_run(level=level, hired=hired), "pension_fund_contribution")
    assert decision.amount == Decimal(employer)
    assert decision.inputs["solidarity"] == Decimal(solidarity)
    assert decision.rule.endswith("employer_funds[PRIAMO].universal_rate")


@pytest.mark.census("autoscuole-unasca")
def test_a_member_of_priamo_adds_the_enrolled_rate() -> None:
    """2.50% of the employer in all, 1% of the worker."""
    fund = PensionFundEnrolment(
        "PRIAMO", Decimal("0.01"), tfr_to_fund=True, enrolled_on=date(2025, 1, 1)
    )
    inputs = _decision(_run(fund=fund), "pension_fund_contribution").inputs
    assert (inputs["employer"], inputs["employee"], inputs["solidarity"]) == (
        Decimal("37.48"),
        Decimal("14.99"),
        Decimal("3.75"),
    )


@pytest.mark.census("autoscuole-unasca")
def test_no_priamo_on_the_fourteenth() -> None:
    """The base is the 'retribuzione mensile'."""
    decision = _decision(_run(run=_FOURTEENTH), "pension_fund_contribution")
    assert decision.amount is None


def _month_gross(level: str, *segments: MonthSegment) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(10)),
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id="autoscuole-unasca",
            level_code=level,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            month_segments=segments,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result.period_gross


@pytest.mark.census("autoscuole-unasca")
def test_nine_days_of_higher_duties() -> None:
    """Level 5 from 10 to 20 March: 71.28 more than the month at level 4."""
    paid = _month_gross(
        "4",
        MonthSegment(date(2026, 3, 1), "4"),
        MonthSegment(date(2026, 3, 10), "5"),
        MonthSegment(date(2026, 3, 21), "4"),
    )
    assert (_month_gross("4"), paid) == (Decimal("1509.81"), Decimal("1581.09"))


@pytest.mark.census("autoscuole-unasca")
def test_the_level_after_the_promotion() -> None:
    """From 10 March for good: 16 of 22 days at level 5, then the whole month.

    Each element to the cent: 288.29 + 893.00 of minimo, 120.66 + 324.25 of
    contingenza and the EDR of 10.33.  1684.04 a month after it.
    """
    paid = _month_gross(
        "5", MonthSegment(date(2026, 3, 1), "4"), MonthSegment(date(2026, 3, 10), "5")
    )
    assert (paid, _month_gross("5")) == (Decimal("1636.53"), Decimal("1684.04"))


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.SUPPLEMENTARY, "19.36"),
        (OvertimeKind.ELASTIC_INCREASE, "20.43"),
        (OvertimeKind.ELASTIC_PLACEMENT, "2.66"),
    ],
    ids=["supplementary", "added", "moved"],
)
def test_the_extra_hours_of_a_part_time(kind: OvertimeKind, amount: str) -> None:
    """Two hours of a worker of 19.5 hours a week."""
    event = OvertimeEvent(date(2026, 6, 10), Decimal(2), kind=kind)
    assert _item(_run(event, hours="19.5"), "evt0") == Decimal(amount)


def _extra(day: date, hours: str, before: str | None = None) -> OvertimeEvent:
    return OvertimeEvent(
        day,
        Decimal(hours),
        kind=OvertimeKind.SUPPLEMENTARY,
        weekly_supplementary_hours_before=None if before is None else Decimal(before),
    )


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("events", "paid"),
    [
        ([_extra(date(2026, 6, 10), "1")], ["8.88"]),
        (
            [_extra(date(2026, 6, 14), "1"), _extra(date(2026, 6, 8), "1")],
            ["10.48", "8.88"],
        ),
        (
            [_extra(date(2026, 6, 14), "1"), _extra(date(2026, 6, 15), "1")],
            ["8.88"] * 2,
        ),
        ([_extra(date(2026, 6, 10), "2", "1")], ["20.96"]),
    ],
    ids=["one-hour", "one-week", "two-weeks", "stated"],
)
def test_the_premium_starts_from_the_second_hour_of_the_week(
    events: list[OvertimeEvent], paid: list[str]
) -> None:
    """A Sunday follows its Monday in one week; Sunday and the next Monday two."""
    result = _run(*events, hours="19.5")
    amounts = [_item(result, f"evt{i}") for i in range(len(events))]

    assert amounts == [Decimal(p) for p in paid]
    assert "overtime_supplementary_week_unknown" not in {i.code for i in result.issues}


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("before", "paid", "warned"), [(None, "19.36", True), ("1", "20.96", False)]
)
def test_a_week_across_two_months(
    before: str | None, paid: str, *, warned: bool
) -> None:
    """Wednesday 1 July 2026: the week starts on 29 June, in another run."""
    july = PayrollRun.regular(2026, 7)
    result = _run(_extra(date(2026, 7, 1), "2", before), run=july, hours="19.5")
    found = [
        i for i in result.issues if i.code == "overtime_supplementary_week_unknown"
    ]

    assert _item(result, "evt0") == Decimal(paid)
    assert [i.blocks for i in found] == ([False] if warned else [])


@pytest.mark.census("autoscuole-unasca")
def test_the_hours_of_several_weeks_have_no_place() -> None:
    """20 hours past a contract of 19.5: more than a week, no premium guessed."""
    result = _run(_extra(date(2026, 6, 10), "20"), hours="19.5")
    (issue,) = (i for i in result.issues if i.code == "overtime_tier_not_applied")

    assert _item(result, "evt0") == Decimal("177.62")
    assert issue.blocks


@pytest.mark.census("autoscuole-unasca")
def test_the_tfr_base_of_a_quadro() -> None:
    """Four scatti and the function allowance in; two hours of overtime out."""
    overtime = OvertimeEvent(date(2026, 6, 10), Decimal(2))
    result = _run(overtime, level="Q", hired=date(2018, 1, 4))
    assert _decision(result, "tfr").inputs["base"] == Decimal("2161.20")


@pytest.mark.census("autoscuole-unasca")
def test_the_tfr_base_of_the_elements_in_place_of_the_funds() -> None:
    """No fund paid: 1509.81 + 16.00 + 3.00, all fixed and continuous."""
    result = _run(funds=frozenset())
    assert _decision(result, "tfr").inputs["base"] == Decimal("1528.81")


@pytest.mark.census("autoscuole-unasca")
def test_a_licence_withdrawn() -> None:
    """June with no work and no pay, or at the level of the other work."""
    unpaid = _run(_NO_WORK)
    assert _item(unpaid, "evt0") == unpaid.period_gross == Decimal("1509.81")
    assert _decision(unpaid, "tfr").inputs["base"] == 0
    assert _run(level="2").period_gross == Decimal("1388.57")


@pytest.mark.census("autoscuole-unasca")
def test_the_permits_for_a_disabled_relative() -> None:
    """Three days: INPS gives back what the days take off."""
    days = tuple(date(2026, 6, d) for d in (8, 9, 10))
    result = _run(DisabilityPermitEvent(days))
    assert (_item(result, "evt0_abs"), _item(result, "evt0_inps")) == (
        Decimal("205.89"),
        Decimal("205.89"),
    )


@pytest.mark.census("autoscuole-unasca")
def test_the_service_of_a_fixed_term_counts() -> None:
    """Two years of a fixed term make one increment."""
    result = _run(hired=date(2024, 3, 1), contract=FixedTerm(renewals=0))
    assert _item(result, "seniority") == Decimal("16.01")


@pytest.mark.census("autoscuole-unasca")
def test_ten_days_of_suspension() -> None:
    """Ten of the 22 days of the month."""
    suspension = AbsenceEvent(
        date(2026, 6, 1),
        Decimal(78),
        end_date=date(2026, 6, 12),
        working_days=10,
        no_pay_due=True,
    )
    assert _item(_run(suspension), "evt0") == Decimal("686.28")


@pytest.mark.census("autoscuole-unasca")
def test_the_elements_of_a_half_time() -> None:
    """Every monthly element is half that of the full time."""
    result = _run(level="Q", hired=date(2012, 1, 1), hours="19.5", roles=_CASHIER)
    parts = ("seniority", "FUNZIONE", "4_NOVEMBRE", "CASSA")
    assert [_item(result, part) for part in parts] == [
        Decimal(amount) for amount in ("59.40", "12.91", "2.22", "39.43")
    ]


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("fine", "absence", "withheld", "codes"),
    [
        ("26.64", None, "26.64", []),
        ("30.00", None, "26.64", ["disciplinary_fine_above_cap"]),
        ("30.00", True, "26.64", ["disciplinary_fine_above_cap"]),
    ],
    ids=["within", "above", "absence"],
)
def test_a_fine_of_at_most_three_hours(
    fine: str, absence: bool | None, withheld: str, codes: list[str]
) -> None:
    """Three hours, below the four of the law, for every level and reason."""
    event = DisciplinaryFineEvent(
        date(2026, 6, 10), Decimal(fine), unjustified_absence=absence
    )
    result = _run(event)
    decision = _decision(result, "disciplinary_fine")
    assert decision.amount == Decimal(withheld)
    assert decision.inputs["ccnl_cap_hours"] == Decimal(3)
    assert [
        i.code for i in result.issues if i.capability == "disciplinary_fine"
    ] == codes


@pytest.mark.census("autoscuole-unasca")
def test_the_hours_of_a_union_meeting() -> None:
    """Eight hours at the hourly quota, and no issue on the multiplier."""
    meeting = OvertimeEvent(
        date(2026, 6, 10), Decimal(8), kind=OvertimeKind.UNION_MEETING
    )
    result = _run(meeting)
    assert _item(result, "evt0") == Decimal("71.05")
    assert not [i for i in result.issues if i.capability == "overtime"]


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("roles", "amount"),
    [(frozenset(), "25.32"), (frozenset({"istruttore_guida"}), "22.87")],
    ids=["others", "instructor"],
)
def test_the_night_overtime_of_the_instructor(
    roles: frozenset[str], amount: str
) -> None:
    """Art. 15 (p. 17): the instructor's weekday night overtime is at 40%.

    Art. 16 c. 6 gives the others 55%.  Level 2, 1388.57 / 170 = 8.168059: two
    hours are 22.87 with 40% and 25.32 with 55%.
    """
    event = OvertimeEvent(date(2026, 6, 10), Decimal(2), kind=OvertimeKind.NIGHT)

    result = _run(event, level="2", roles=roles, hired=date(2026, 1, 1))

    assert _item(result, "evt0") == Decimal(amount)


@pytest.mark.census("autoscuole-unasca")
def test_the_first_four_weekly_hours_of_overtime() -> None:
    """Art. 16 c. 6 (p. 18): 15%, 15%, 25% and 30% from the 40th hour.

    Level 4, 1509.81 / 170 = 8.881235: four hours are 35.52 and the premiums
    8.881235 x 0.85 = 7.55, 43.07.
    """
    event = OvertimeEvent(
        date(2026, 6, 10), Decimal(4), weekly_hours_before=Decimal(39)
    )

    result = _run(event, hired=date(2026, 1, 1))

    assert _item(result, "evt0") == Decimal("43.07")
