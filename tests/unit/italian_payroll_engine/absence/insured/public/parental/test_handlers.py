"""The administration replaces lost pay at the contract or statutory share."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.parental.hourly.models import (
    ParentalHourlyClause,
)
from italian_payroll_engine.absence.insured.public.models import PublicLeave
from italian_payroll_engine.absence.insured.public.parental.handlers import (
    handle_public_parental,
    handle_public_parental_hours,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    LeaveHours,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.public.builders import (
    BORN,
    NURSING,
    WEEK,
    clause,
    context,
    excluding,
    no_hourly_base,
    run_handler,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.event.handlers import EventEffect

_RULE = clause(PublicLeave.PARENTAL, max_days=30)
_END = date(2025, 9, 1)
# One 1/26 quota: the tabellare and four fixed elements rounded separately.
_DAY = sum(map(Decimal, ("79.87", "3.38", "0.80", "2.96", "1.39")))
# 3.6 hours at the ordinary hourly quota: 2298.21 / 156 * 3.6.
_HALF_DAY = Decimal("53.04")


def _day(
    before: int | None, *, parental_base_pay: InpsSicknessBase | None = None
) -> ParentalLeaveEvent:
    """Return a March leave with the first 30 statutory days used.

    Returns:
        The one-day request with the stated contract history and facts.
    """
    return ParentalLeaveEvent(
        WEEK[0],
        WEEK[0],
        BORN,
        ParentalLeaveTaken(30, 30, 0),
        protection_ended_on=_END,
        topped_up_days_before=before,
        parental_base_pay=parental_base_pay,
    )


def _hours(
    before: Decimal | None, *, local_hourly_agreement: bool | None = False
) -> HourlyParentalLeaveEvent:
    """Return half a day of March parental leave.

    Returns:
        The hourly request with the stated contract history and facts.
    """
    return HourlyParentalLeaveEvent(
        (
            LeaveHours(date(2026, 2, 27), Decimal("3.6")),
            LeaveHours(WEEK[0], Decimal("3.6")),
        ),
        BORN,
        ParentalLeaveTaken(30, 30, 0),
        Decimal("7.2"),
        protection_ended_on=_END,
        topped_up_days_before=before,
        local_hourly_agreement=local_hourly_agreement,
    )


@pytest.mark.parametrize(
    ("before", "share", "history_block"),
    [(29, "1", False), (30, "0.8", False), (31, "0.8", False), (None, "0.8", True)],
)
def test_daily_top_up_ends_at_thirty(
    before: int | None,
    share: str,
    *,
    history_block: bool,
) -> None:
    """The thirtieth day is whole, then 80%; missing history cannot grant full pay."""
    effect = run_handler(handle_public_parental, _day(before), _RULE)
    paid = _DAY * Decimal(share)
    assert [item.amount for item in effect.items] == [_DAY, paid]
    assert effect.tfr_delta == 0
    assert effect.figurative_pay == _DAY - paid
    (decision,) = effect.decisions
    assert (
        decision.inputs["first_day"]
        == decision.inputs["last_day"]
        == WEEK[0].isoformat()
    )
    assert decision.source == _RULE.provenance.location
    assert [(issue.code, issue.blocks) for issue in effect.issues] == (
        [("parental_top_up_history_unknown", True)] if history_block else []
    )


@pytest.mark.parametrize("difference", [-1, 0, 1])
def test_statutory_floor_compares_previous_theoretical_pay(difference: int) -> None:
    """At or below current fixed pay there is no statutory-floor notice."""
    monthly = Decimal("2298.21")
    base = InpsSicknessBase(monthly + difference, Decimal(0))
    effect = run_handler(
        handle_public_parental, _day(30, parental_base_pay=base), _RULE
    )
    paid = _DAY * Decimal("0.8")
    assert [item.amount for item in effect.items] == [_DAY, paid]
    if difference > 0:
        (issue,) = effect.issues
        # 70.72 * 1.00 / 2298.21 = 0.03077, rounded to cents.
        assert issue.message == (
            "the month before the leave has 2299.21 of pay, more than the 2298.21 "
            "of fixed pay the days are paid on: if the indemnity of the law, which "
            "holds the shift and variable pay, is the least due (art. 2 c. 2 "
            "D.Lgs. 151/2001), the days after the first ones are owed up to 0.03 more"
        )
        assert (issue.code, issue.blocks) == ("public_leave_statutory_floor", False)
        assert issue.capability == "parental_leave"
        assert issue.status is CalculationStatus.PROVISIONAL
        assert issue.cause is IssueCause.CONDITION
    else:
        assert not effect.issues


@pytest.mark.parametrize(
    ("handle", "event"),
    [
        (handle_public_parental, _day(0)),
        (handle_public_parental_hours, _hours(Decimal(0))),
    ],
)
@pytest.mark.parametrize("missing", ["clause", "quota"])
def test_missing_pricing_inputs_block(
    handle: Callable[..., EventEffect],
    event: object,
    missing: str,
) -> None:
    """Neither a missing clause nor a missing daily quota falls back to INPS."""
    if missing == "clause":
        effect = run_handler(handle, event)
        code = "public_leave_clause_unread"
    else:
        effect = run_handler(handle, event, _RULE, pay=None)
        code = "insured_absence_without_daily_quota"
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        code,
        "parental_leave",
        True,
    )


@pytest.mark.parametrize(
    ("before", "share"),
    [("29", "1"), ("29.25", "0.9"), ("29.5", "0.8")],
)
def test_hourly_top_up_uses_fractional_entitlement(before: str, share: str) -> None:
    """With a quarter day left, half the hours are paid whole and half at 80%."""
    effect = run_handler(handle_public_parental_hours, _hours(Decimal(before)), _RULE)
    paid = (_HALF_DAY * Decimal(share)).quantize(Decimal("0.01"))
    assert [item.amount for item in effect.items] == [_HALF_DAY, paid]
    assert effect.figurative_pay == _HALF_DAY - paid
    assert effect.tfr_delta == 0
    assert effect.decisions[0].source == _RULE.provenance.location
    assert not effect.issues
    assert not effect.limitations


@pytest.mark.parametrize("whole", [True, False])
def test_typical_hours_without_a_rate(*, whole: bool) -> None:
    """Unpriced hours leave the decision without an amount, even when paid whole."""
    event = _hours(Decimal(0 if whole else 30))
    effect = run_handler(
        handle_public_parental_hours, event, _RULE, ctx=no_hourly_base()
    )
    assert not effect.items
    (issue,) = effect.issues
    assert issue.code == (
        "public_leave_hours_paid_whole" if whole else "parental_hours_underived"
    )
    assert issue.blocks is not whole
    assert issue.capability == "parental_leave"
    if whole:
        assert issue.message.startswith("3.6 hours of leave are paid whole:")
    (decision,) = effect.decisions
    assert (decision.status, decision.reason_code) == (
        (CalculationStatus.FINAL, "public_leave_hours_paid_whole")
        if whole
        else (CalculationStatus.INCOMPLETE, "public_leave_hours_unpriced")
    )
    assert decision.inputs["hours_not_priced"] == Decimal("3.6")
    assert decision.amount is None


def test_daily_hourly_clause_does_not_need_an_overtime_base() -> None:
    """A daily-quota clause prices six hours as 2298.21 / 26 = 88.39."""
    work = present(load_ccnl("universita-aran").work_rules)
    quota = ParentalHourlyClause.model_validate(
        present(work.parental_hourly).model_dump()
    )
    effect = run_handler(
        handle_public_parental_hours,
        replace(
            _hours(Decimal(30)),
            hours=(LeaveHours(WEEK[0], Decimal(6)),),
            average_daily_hours=Decimal(6),
        ),
        _RULE,
        ctx=no_hourly_base(),
        hourly_clause=quota,
    )
    assert [item.amount for item in effect.items] == [
        Decimal("88.39"),
        Decimal("70.71"),
    ]
    assert not effect.issues


def test_unstated_agreement_and_history_are_two_blocking_facts() -> None:
    """The statutory share can be priced but both facts are needed to finalize it."""
    effect = run_handler(
        handle_public_parental_hours, _hours(None, local_hourly_agreement=None), _RULE
    )
    assert [(issue.code, issue.fact, issue.blocks) for issue in effect.issues] == [
        ("parental_top_up_history_unknown", "topped_up_days_before", True),
        ("parental_hourly_agreement_unknown", "local_hourly_agreement", True),
    ]
    assert all(i.capability == "parental_leave" for i in effect.issues)


@pytest.mark.parametrize("hourly", [False, True])
def test_leave_outside_the_run_names_its_event_and_capability(*, hourly: bool) -> None:
    """The March leave cannot be priced by the April payroll period."""
    handler = handle_public_parental_hours if hourly else handle_public_parental
    event = _hours(Decimal(30)) if hourly else _day(30)
    with pytest.raises(InvalidInputError) as error:
        run_handler(handler, event, _RULE, ctx=context(month=4))
    assert (error.value.feature, error.value.field) == (
        "parental_leave",
        type(event).__name__,
    )


def test_prolongation_uses_statutory_share_not_the_contract_allowance() -> None:
    """Art. 33 pays 30% of 88.40 = 26.52, even without ordinary days used."""
    event = replace(_day(0), prolonged=True)
    effect = run_handler(handle_public_parental, event, _RULE)
    assert [i.amount for i in effect.items] == [_DAY, Decimal("26.52")]
    assert not effect.issues


def test_floor_excludes_days_at_the_clause_share() -> None:
    """At the clause's 80% share, 88.40 x .8 = 70.72 gets no after-clause notice."""
    rule = clause(PublicLeave.PARENTAL, max_days=30, share=Decimal("0.8"))
    event = _day(0, parental_base_pay=InpsSicknessBase(Decimal(2400), Decimal(0)))
    effect = run_handler(handle_public_parental, event, rule)
    assert [i.amount for i in effect.items] == [_DAY, Decimal("70.72")]
    assert not effect.issues


def test_daily_leave_keeps_only_the_paid_day_in_tfs() -> None:
    """The last 30% day and first unpaid day split 176.79: 26.52 paid, 88.40 off TFS."""
    event = replace(
        _day(30),
        ended_on=WEEK[1],
        taken=ParentalLeaveTaken(90, 90, 89),
        individual_income=Decimal(100000),
        prolonged=False,
    )
    effect = run_handler(handle_public_parental, event, _RULE)
    assert [i.amount for i in effect.items] == [Decimal("176.79"), Decimal("26.52")]
    assert (effect.tfr_delta, effect.figurative_pay) == (
        Decimal("-88.40"),
        Decimal("150.27"),
    )


@pytest.mark.parametrize("hourly", [False, True])
def test_unstated_protection_end_preserves_the_day_quota_notice(
    *, hourly: bool
) -> None:
    """A 2022 birth leaves the enhanced cohort uncertain; reduced pay is used."""
    handler = handle_public_parental_hours if hourly else handle_public_parental
    event = _hours(Decimal(30)) if hourly else _day(30)
    event = replace(event, child_born_on=date(2022, 9, 1), protection_ended_on=None)
    payer = replace(present(present(context().insured).public), day_unsettled=True)
    effect = run_handler(handler, event, _RULE, public=payer)
    assert [(i.code, i.fact, i.blocks) for i in effect.issues] == [
        ("public_leave_day_unsettled", None, False),
        ("parental_protection_end_unknown", "protection_ended_on", True),
    ]


def test_unpriced_reduced_hours_preserve_the_missing_history_issue() -> None:
    """Both the missing top-up counter and the unavailable rate block reduced hours."""
    effect = run_handler(
        handle_public_parental_hours, _hours(None), _RULE, ctx=no_hourly_base()
    )
    assert [i.code for i in effect.issues] == [
        "parental_top_up_history_unknown",
        "parental_hours_underived",
    ]


@pytest.mark.parametrize(
    ("before", "paid", "more"),
    [
        (27, "176.79", None),
        (28, "176.79", None),
        (29, "159.11", "3.08"),
        (30, "141.43", "6.15"),
        (31, "141.43", "6.15"),
    ],
)
def test_daily_floor_at_the_allowance_boundary(
    before: int, paid: str, more: str | None
) -> None:
    """Two whole-day requests cost 176.79; no daily request can split a day.

    One day after the cap: 176.79 / 2 x 80% = 70.72; the gap is
    70.72 x 100 / 2298.21 = 3.08. Two days: 176.79 x 80% = 141.43,
    and 141.43 x 100 / 2298.21 = 6.15. No statutory days means no notice.
    """
    event = replace(
        _day(
            before, parental_base_pay=InpsSicknessBase(Decimal("2398.21"), Decimal(0))
        ),
        ended_on=WEEK[1],
    )
    effect = run_handler(handle_public_parental, event, _RULE)
    assert [i.amount for i in effect.items] == [Decimal("176.79"), Decimal(paid)]
    assert [i.message.rsplit("up to ", 1)[-1] for i in effect.issues] == (
        [] if more is None else [f"{more} more"]
    )


@pytest.mark.parametrize(
    ("before", "paid", "more"),
    [
        ("28.99", "106.07", None),
        ("29", "106.07", None),
        ("29.01", "105.86", "0.04"),
        ("29.49", "95.68", "1.81"),
        ("29.5", "95.46", "1.85"),
        ("29.51", "95.25", "1.88"),
        ("29.75", "90.16", "2.77"),
        ("29.99", "85.07", "3.66"),
        ("30", "84.86", "3.69"),
        ("30.01", "84.86", "3.69"),
    ],
)
def test_hourly_floor_applies_only_to_the_reduced_hours_in_the_span(
    before: str, paid: str, more: str | None
) -> None:
    """Two 3.6h halves cost 2298.21 / 156 x 7.2 = 106.07.

    The fractions past the cap are 0, 0, .01, .49, .50, .51, .75, .99,
    1 and 1. At 80% these buy 0, 0, .85, 41.58, 42.43, 43.28, 63.64,
    84.01, 84.86 and 84.86 of statutory pay, respectively. Multiply each
    nonzero amount by 100 / 2298.21 for the notice. In particular at 29.75,
    only 1.8h of the first day and 3.6h of the second count: 106.07 x 5.4/7.2
    x .80 = 63.64, and 63.64 x 100 / 2298.21 = 2.77, not 3.92 on all 90.16.
    """
    event = replace(
        _hours(Decimal(before)),
        hours=(
            LeaveHours(WEEK[0], Decimal("3.6")),
            LeaveHours(WEEK[1], Decimal("3.6")),
        ),
        parental_base_pay=InpsSicknessBase(Decimal("2398.21"), Decimal(0)),
    )
    effect = run_handler(handle_public_parental_hours, event, _RULE)
    assert [i.amount for i in effect.items] == [Decimal("106.07"), Decimal(paid)]
    assert [i.code for i in effect.issues] == (
        [] if more is None else ["public_leave_statutory_floor"]
    )
    assert [i.message.rsplit("up to ", 1)[-1] for i in effect.issues] == (
        [] if more is None else [f"{more} more"]
    )


def test_hourly_floor_counts_earlier_hours_and_keeps_each_statutory_rate() -> None:
    """February consumes half a day; the last whole-paid quarter is in March.

    Of the 7.2h in March (106.07), 1.8h are paid whole, 1.8h at 30%, and
    3.6h are unpaid: 106.07 x (.25 + .25 x .30) = 34.47 paid. The floor
    uses only 106.07 x .25 x .30 = 7.96; 7.96 x 100 / 2298.21 = 0.35.
    April is not part of this payslip either.
    """
    equivalence = ParentalHourlyClause(
        month_hours=Decimal(216), provenance=_RULE.provenance
    )
    event = replace(
        _hours(Decimal("29.25")),
        hours=(
            LeaveHours(date(2026, 2, 27), Decimal("3.6")),
            LeaveHours(WEEK[0], Decimal("7.2")),
            LeaveHours(date(2026, 4, 1), Decimal("3.6")),
        ),
        taken=ParentalLeaveTaken(90, 90, 89),
        individual_income=Decimal(100000),
        parental_base_pay=InpsSicknessBase(Decimal("2398.21"), Decimal(0)),
    )
    effect = run_handler(
        handle_public_parental_hours, event, _RULE, hourly_clause=equivalence
    )
    assert [i.amount for i in effect.items] == [Decimal("106.07"), Decimal("34.47")]
    (issue,) = effect.issues
    assert issue.code == "public_leave_statutory_floor"
    assert issue.message.endswith("are owed up to 0.35 more")


@pytest.mark.parametrize("income", [None, Decimal(10000)])
def test_unpublished_pension_minimum_requires_stated_income(
    income: Decimal | None,
) -> None:
    """After 90 own and 90 shared days, income and the pension minimum matter."""
    rates = present(context().insured).rates
    parental = rates.parental.model_copy(update={"minimum_pension_yearly": {}})
    event = replace(
        _hours(Decimal(30)),
        taken=ParentalLeaveTaken(90, 90, 90),
        individual_income=income,
    )
    effect = run_handler(
        handle_public_parental_hours,
        event,
        _RULE,
        rates=rates.model_copy(update={"parental": parental}),
    )
    if income is None:
        (issue,) = effect.issues
        assert (issue.code, issue.fact, issue.capability) == (
            "parental_income_unknown",
            "individual_income",
            "parental_leave",
        )
        assert not effect.limitations
    else:
        assert not effect.issues
        assert effect.limitations == ("parental_income_condition",)


@pytest.mark.parametrize("monthly_equivalence", [False, True])
def test_partial_equivalent_day_requires_a_monthly_hours_clause(
    *, monthly_equivalence: bool
) -> None:
    """A 3.6-hour half-day of a 216-hour month is payable at 53.04 x 80% = 42.43."""
    equivalence = ParentalHourlyClause(
        day_hours=None if monthly_equivalence else Decimal("7.2"),
        month_hours=Decimal(216) if monthly_equivalence else None,
        provenance=_RULE.provenance,
    )
    event = replace(_hours(Decimal(30)), hours=(LeaveHours(WEEK[0], Decimal("3.6")),))
    if not monthly_equivalence:
        with pytest.raises(InvalidInputError, match="must make whole days of leave"):
            run_handler(
                handle_public_parental_hours, event, _RULE, hourly_clause=equivalence
            )
    else:
        effect = run_handler(
            handle_public_parental_hours, event, _RULE, hourly_clause=equivalence
        )
        assert [i.amount for i in effect.items] == [_HALF_DAY, Decimal("42.43")]
        assert not effect.issues


_WITHOUT_NURSING = clause(
    PublicLeave.PARENTAL, max_days=30, not_paid=excluding(NURSING)
)


@pytest.mark.parametrize(
    ("before", "paid", "figurative"),
    [(29, "85.02", "0.00"), (30, "70.72", "17.68")],
)
def test_the_allowance_is_out_of_the_first_days_alone(
    before: int, paid: str, figurative: str
) -> None:
    """87.79 of 2,298.21 off the thirtieth day; the 80% is of the whole 88.40."""
    effect = run_handler(handle_public_parental, _day(before), _WITHOUT_NURSING)

    assert [str(i.amount) for i in effect.items] == ["88.40", paid]
    assert effect.tfr_delta == 0
    assert effect.figurative_pay == Decimal(figurative)
    assert not effect.issues


@pytest.mark.parametrize(
    ("before", "paid", "figurative"),
    [("29", "51.01", "0"), ("29.25", "46.72", "5.30"), ("29.5", "42.43", "10.61")],
)
def test_the_allowance_is_out_of_the_first_hours_alone(
    before: str, paid: str, figurative: str
) -> None:
    """53.04 for half a day: a quarter of a day left loses half of 2.03."""
    event = _hours(Decimal(before))

    effect = run_handler(handle_public_parental_hours, event, _WITHOUT_NURSING)

    assert [str(i.amount) for i in effect.items] == ["53.04", paid]
    assert effect.tfr_delta == 0
    assert effect.figurative_pay == Decimal(figurative)


def test_first_hours_without_a_price_block_with_an_allowance_not_paid() -> None:
    """They are not paid whole: the part of the allowance has no amount."""
    effect = run_handler(
        handle_public_parental_hours,
        _hours(Decimal(0)),
        _WITHOUT_NURSING,
        ctx=no_hourly_base(),
    )

    assert [(i.code, i.blocks) for i in effect.issues] == [
        ("parental_hours_underived", True)
    ]
    (decision,) = effect.decisions
    assert decision.reason_code == "public_leave_hours_unpriced"
