"""Cash settlement and payer of protected leave in a private-sector contract."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.violence.handlers import (
    _handle_gender_violence_leave,
)
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
)
from italian_payroll_engine.inputs import FixedTerm, WorkerCategory
from italian_payroll_engine.pay_item.policies import PolicyResolver, _Rule
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.unit.italian_payroll_engine.absence.insured.public.builders import context

_FIRST = date(2026, 4, 7)
_NEXT = date(2026, 4, 8)
# Commercio IV: 1823.00 / 26, with each fixed element rounded separately.
_DAILY = Decimal("70.11")


@pytest.mark.parametrize("added_days", [(), (date(2026, 4, 9),)])
def test_a_day_shared_with_inps_pays_the_employer_fraction(
    added_days: tuple[date, ...],
) -> None:
    """The last statutory day is split over two dates, before employer-only days."""
    ctx = context("commercio-confcommercio", "4", month=4)
    leave = GenderViolenceLeaveEvent(
        (_NEXT, *added_days),
        (LeaveHours(_FIRST, Decimal(2)),),
        violence_base_pay=InpsSicknessBase(Decimal(1800), Decimal(0)),
        days_taken_before=Decimal(89),
    )
    effect = _handle_gender_violence_leave(leave, ctx)
    # Art. 17: full current pay on the employer half, 70.11 / 2, rounded up.
    # INPS owes 1800 / 30 plus two ratei (1800 * 2 / 12 / 30), i.e. 70.00.
    hourly = Decimal("21.70")  # 1823.00 / 168 * 2.
    deduction = Decimal("140.23") if added_days else _DAILY  # Prorate together.
    own = Decimal("35.06") + _DAILY * len(added_days)
    assert {item.item_id: item.amount for item in effect.items} == {
        "evt0_abs": deduction,
        "evt0_habs": hourly,
        "evt0_inps": Decimal(70),
        "evt0_own": own,
    }
    assert {
        item.item_id for item in effect.items if item.kind == "absence_deduction"
    } == {
        "evt0_abs",
        "evt0_habs",
    }
    assert effect.cover is DayCover.INSURER
    assert not effect.issues
    (decision,) = effect.decisions
    assert decision.inputs["first_day"] == _FIRST.isoformat()
    assert decision.inputs["last_day"] == (added_days or (_NEXT,))[-1].isoformat()
    assert decision.inputs["deduction"] == deduction + hourly
    assert decision.inputs["integration"] == own
    assert decision.status is CalculationStatus.FINAL
    assert decision.inputs["indemnity_advanced"] == "yes"
    assert decision.amount == Decimal(70) + own


@pytest.mark.parametrize("whole_days", [(), (date(2026, 8, 4),)])
def test_employer_hourly_extension_pays_only_minimum_and_drops_accrual(
    whole_days: tuple[date, ...],
) -> None:
    """Acconciatura art. 61 bis: 30% of tabellare only, no TFR for the extension."""
    ctx = context(
        "acconciatura-estetica-confartigianato", "3", WorkerCategory.OPERAIO, 8
    )
    leave = GenderViolenceLeaveEvent(
        days=whole_days,
        hours=(LeaveHours(date(2026, 8, 3), Decimal(4)),),
        days_taken_before=Decimal(90),
    )
    effect = _handle_gender_violence_leave(leave, ctx)
    # 1495.25 / 173 * 4 deducted; 1472.00 / 173 * (4 or 12) * 30% paid.
    own = Decimal("30.63" if whole_days else "10.21")
    expected = {"evt0_habs": Decimal("34.57"), "evt0_own": own}
    if whole_days:
        # The eight-hour quota rounds the minimum and increments separately.
        expected["evt0_abs"] = Decimal("68.07") + Decimal("1.08")
    assert {item.item_id: item.amount for item in effect.items} == expected
    assert effect.cover is DayCover.EMPLOYER
    assert not effect.issues
    (decision,) = effect.decisions
    assert decision.inputs["indemnity"] == 0
    assert decision.inputs["integration"] == own
    # The full absent hours leave the TFR base; the substitute pay stays out.
    assert effect.tfr_delta == -Decimal("34.57") - expected.get("evt0_abs", Decimal(0))


@pytest.mark.parametrize("hourly_known", [True, False])
def test_statutory_half_day_needs_both_pay_bases(*, hourly_known: bool) -> None:
    """Missing bases flag the fallback indemnity and, if needed, the unpriced hours."""
    ctx = context("commercio-confcommercio", "4", month=4)
    ctx = replace(ctx, insured=replace(present(ctx.insured), rules=None))
    if not hourly_known:
        ctx = replace(ctx, hourly=HourlyTerms())
    leave = GenderViolenceLeaveEvent(hours=(LeaveHours(_FIRST, Decimal(2)),))
    effect = _handle_gender_violence_leave(leave, ctx)
    cash = {item.item_id: item.amount for item in effect.items}
    # Fixed pay plus 2 ratei, over 30 days, for half a statutory day.
    assert cash.pop("evt0_inps") == Decimal("35.45")  # 1823 * 14 / 12 / 30 / 2
    assert cash == ({"evt0_habs": Decimal("21.70")} if hourly_known else {})
    expected = [("violence_base_pay_unknown", True)]
    if not hourly_known:
        expected.append(("gender_violence_hours_underived", True))
    assert [(issue.code, issue.blocks) for issue in effect.issues] == expected
    assert {issue.capability for issue in effect.issues} == {"gender_violence_leave"}
    assert effect.cover is DayCover.INSURER


def test_missing_quota_prevents_any_settlement() -> None:
    """Without a daily quota, the handler posts nothing and blocks the result."""
    ctx = context("commercio-confcommercio", "4", month=4)
    effect = _handle_gender_violence_leave(
        GenderViolenceLeaveEvent((_FIRST,)),
        replace(ctx, insured=replace(present(ctx.insured), pay=None)),
    )
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        "insured_absence_without_daily_quota",
        "gender_violence_leave",
        True,
    )


def test_leave_outside_the_run_names_its_capability() -> None:
    """A leave processed in the wrong month is rejected as gender violence leave."""
    ctx = context("commercio-confcommercio", "4", month=3)
    with pytest.raises(InvalidInputError) as rejected:
        _handle_gender_violence_leave(GenderViolenceLeaveEvent((_FIRST,)), ctx)
    assert rejected.value.feature == "gender_violence_leave"


def test_unknown_seasonal_payer_notice_names_the_leave() -> None:
    """The provisional advance carries a payer notice for this capability."""
    ctx = context("turismo-federalberghi", "4", month=4, contract=FixedTerm(renewals=0))
    event = GenderViolenceLeaveEvent(
        (_FIRST,), violence_base_pay=InpsSicknessBase(Decimal(1800), Decimal(0))
    )
    effect = _handle_gender_violence_leave(event, ctx)
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        "inps_seasonal_payer_unknown",
        "gender_violence_leave",
        False,
    )


@pytest.mark.parametrize(("accrues", "tfr"), [(True, "99"), (False, "-293")])
def test_shared_month_prices_only_the_saturday_inside_the_extension(
    *, accrues: bool, tfr: str
) -> None:
    """Month-based leave counts the employer's Saturday, not the payer boundary."""
    ctx = context("commercio-confcommercio", "4")
    terms = present(ctx.insured)
    rules = present(terms.rules)
    clause = present(rules.gender_violence).model_copy(
        update={
            "employer_days": None,
            "employer_months": 2,
            "employer_rate": Decimal("0.5"),
            "no_accrual": not accrues,
        }
    )
    school = load_ccnl("istruzione-ricerca-aran")
    allowance = next(a for level in school.levels for a in level.fixed_allowances)
    excluded = allowance.model_copy(
        update={"tfr_relevant": False, "absence_relevant": True}
    )
    statutory = date(2026, 3, 6)  # Friday; Saturday 7 is between the two payers.
    added = (date(2026, 3, 9), date(2026, 3, 13), date(2026, 3, 16))
    pay = MonthPay(
        MonthlyPayChain(Decimal(2080), Decimal(0), ((excluded, Decimal(520)),)),
        DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        2,
        Decimal(0),
        agreed_share=Decimal(260),
        tfr_share=Decimal(520),
        piecework={statutory: Decimal(7), added[0]: Decimal(12)},
        room=Decimal(480),
    )
    insured = replace(
        terms, pay=pay, rules=rules.model_copy(update={"gender_violence": clause})
    )
    leave = GenderViolenceLeaveEvent(
        (statutory, *added),
        violence_base_pay=InpsSicknessBase(Decimal(1800), Decimal(0)),
        days_taken_before=Decimal(89),
    )
    effect = _handle_gender_violence_leave(leave, replace(ctx, insured=insured))
    # Five payable days including Saturday 14 at 100/day, capped at 480.
    # Employer: half of (four quotas + 12 piecework - 20 closing adjustment).
    # Diaria: 10 for the INPS day plus 5 for each of the three named added days.
    expected = {"evt0_abs": 480, "evt0_inps": 70, "evt0_own": 196, "evt0_diaria": 25}
    assert {item.item_id: item.amount for item in effect.items} == expected
    (decision,) = effect.decisions
    assert decision.inputs["integration"] == Decimal(196 + 25)
    # With accrual: 4 * 20 + 7 + 12. Without: 20 + 7 - 400 * (1 - 20%).
    assert effect.tfr_delta == Decimal(tfr)


@pytest.mark.parametrize("before", [0, 90], ids=["statutory", "extension"])
def test_part_time_hourly_diaria_uses_the_workers_monthly_hours(before: int) -> None:
    """Both payers use 84 monthly hours for the diaria of a half-time worker."""
    ctx = context("commercio-confcommercio", "4", month=4)
    terms = present(ctx.insured)
    pay = present(terms.pay)
    half = Decimal("0.5")
    pay = replace(
        pay,
        chain=pay.chain.prorated(half, Decimal(1)),
        agreed_share=Decimal(84),
        tfr_share=Decimal(84),
    )
    insured = replace(terms, pay=pay, part_time=half)
    hourly = replace(ctx.hourly, part_time=True, day_share=half)
    leave = GenderViolenceLeaveEvent(
        hours=(LeaveHours(_FIRST, Decimal(2)),),
        violence_base_pay=InpsSicknessBase(Decimal(900), Decimal(0)),
        days_taken_before=Decimal(before),
    )
    effect = _handle_gender_violence_leave(
        leave, replace(ctx, insured=insured, hourly=hourly)
    )
    cash = {item.item_id: item.amount for item in effect.items}
    assert cash["evt0_diaria"] == Decimal(2)  # 84 euros * 2 hours / (168 hours * 0.5).
    if before:
        # Commercio pays all of the current hourly quota: 1823 / 168 * 2.
        assert cash["evt0_own"] == Decimal("21.70")


def test_tfr_suspension_preserves_the_posted_tfr_delta() -> None:
    """A configured policy's deduction is retained when the handler adds accrual."""
    ctx = context("commercio-confcommercio", "4", month=4)
    terms = present(ctx.insured)
    pay = replace(present(terms.pay), tfr_share=Decimal(26))
    # Use an explicit policy rather than the bundled TFR exclusion, to give the
    # posting a nonzero delta before suspension accrual is applied.
    integration = _Rule(
        policy_id="test/absence_integration",
        policy_version="1",
        kinds=("absence_integration_item",),
        effective_from=date(2026, 1, 1),
        effective_until=None,
        tax="ordinary",
        contribution="included",
        tfr="included",
        cost="employee_cash",
        legal_basis="Synthetic policy for TFR delta accumulation",
    )
    maternity = replace(
        integration,
        policy_id="test/maternity",
        kinds=("maternity_item",),
        contribution="excluded",
        tfr="excluded",
    )
    leave = GenderViolenceLeaveEvent(
        (_FIRST,), violence_base_pay=InpsSicknessBase(Decimal(1800), Decimal(0))
    )
    effect = _handle_gender_violence_leave(
        leave,
        replace(
            ctx,
            insured=replace(terms, pay=pay),
            resolver=PolicyResolver([integration, maternity]),
        ),
    )
    # The policy deducts the daily quota; one day adds 26 / 26 of the TFR share.
    assert effect.tfr_delta == -_DAILY + Decimal(1)


def test_hourly_worker_retains_normal_tfr_on_whole_and_hourly_leave() -> None:
    """Both a normal workday and the separately reported hours accrue TFR."""
    ctx = context(
        "edilizia-artigianato-cna", "2", WorkerCategory.OPERAIO, hours_worked=80
    )
    terms = present(ctx.insured)
    absence = replace(present(terms.absence), tfr_hour=Decimal(12))
    leave = GenderViolenceLeaveEvent(
        (date(2026, 3, 5),),
        (LeaveHours(date(2026, 3, 6), Decimal(3)),),
        violence_base_pay=InpsSicknessBase(Decimal(1800), Decimal(0)),
    )
    effect = _handle_gender_violence_leave(
        leave, replace(ctx, insured=replace(terms, absence=absence))
    )
    # A full day of 40 / 5 hours plus 3 separately reported hours, at 12 per hour.
    assert effect.tfr_delta == Decimal(132)
    assert all(item.kind != "absence_deduction" for item in effect.items)


def test_underived_hours_add_nothing_to_the_employers_pay_of_whole_days() -> None:
    """Without an hourly base the extension pays the whole day only: 70.11."""
    ctx = replace(
        context("commercio-confcommercio", "4", month=4), hourly=HourlyTerms()
    )
    leave = GenderViolenceLeaveEvent(
        (_NEXT,), (LeaveHours(_FIRST, Decimal(2)),), days_taken_before=Decimal(90)
    )
    effect = _handle_gender_violence_leave(leave, ctx)
    assert {item.item_id: item.amount for item in effect.items} == {
        "evt0_abs": _DAILY,
        "evt0_own": _DAILY,
    }
    assert [issue.code for issue in effect.issues] == [
        "gender_violence_hours_underived"
    ]
