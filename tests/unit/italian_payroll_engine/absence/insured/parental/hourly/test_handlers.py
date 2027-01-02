"""A parental leave by the hour, Metalmeccanico Federmeccanica C3.

C3, 2158.26 EUR a month, hourly divisor 173, an average day of 8 hours:
4 hours of leave on 2 to 5 March 2026, two days of leave of a child born
on 1 June 2025, its maternity ended on 1 September 2025: the 2025 cohort
pays three months at 80% while the child is under six.

- Deduction: 16 hours at 2158.26 / 173: 199.61, out of the INPS and TFR
  bases.
- Indemnity: the daily base on the pay of the run, 2158.26 / 30 plus the
  rateo of the 13th, 2158.26 / 360: 77.937; four half days at 80%: 77.937
  * 0.80 * 4 / 2 = 124.70.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from fractions import Fraction
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.parental.hourly.handlers import (
    _day_hours,
    _deduction,
    _handle_hourly_parental,
)
from italian_payroll_engine.absence.insured.parental.hourly.rules import (
    HourlyDays,
    hourly_top_up,
)
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import FixedTerm, WeeklyHours, WorkerCategory
from italian_payroll_engine.pay_item.facade import AbsenceIntegrationItem, MaternityItem
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.rules import MonthPay

D = Decimal
_BORN = date(2025, 6, 1)
_HALF_DAYS = HourlyDays({
    date(2026, 3, 2): ((Fraction(1, 2), Decimal("0.3")),),
    date(2026, 3, 3): ((Fraction(1, 2), Decimal("0.3")),),
})


def _leave(
    *days: int, average: Decimal = Decimal(8), born: date = _BORN
) -> HourlyParentalLeaveEvent:
    return HourlyParentalLeaveEvent(
        tuple(LeaveHours(date(2026, 3, d), average / 2) for d in days),
        born,
        ParentalLeaveTaken(0, 0, 0),
        average,
        protection_ended_on=date(2025, 9, 1),
    )


@pytest.mark.census("materiali-costruzione-lapidei-confapi")
def test_half_day_remaining_under_collective_cap() -> None:
    """With 89.5 of 90 days used, two four-hour days yield one half-day.

    At 2400/30 + 2400/360 = 86.6667 per day, the 50%-less-30%
    supplement for a single half-day is 86.6667 * 0.20 / 2 = 8.67.
    """
    leave = HourlyParentalLeaveEvent(
        (
            LeaveHours(date(2026, 3, 2), Decimal(4)),
            LeaveHours(date(2026, 3, 3), Decimal(4)),
        ),
        date(2022, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
        parental_base_pay=InpsSicknessBase(Decimal(2400), Decimal(0)),
        topped_up_days_before=Decimal("89.5"),
    )
    work_rules = load_ccnl("materiali-costruzione-lapidei-confapi").work_rules
    assert work_rules is not None
    assert work_rules.insured_absence is not None
    rule = work_rules.insured_absence.parental
    assert hourly_top_up(
        leave,
        _HALF_DAYS,
        (date(2026, 3, 1), date(2026, 3, 31)),
        Decimal(2400) / 30 + Decimal(2400) / 360,
        rule,
        Decimal("0.3"),
        cast("MonthPay", SimpleNamespace(monthly=Decimal(2400))),
    ) == (Decimal("8.67"), Decimal("0.5"))


def test_no_daily_quota_blocks_hourly_leave() -> None:
    """Without a CCNL absence quota nothing is posted or decided."""
    effect = _handle_hourly_parental(
        _leave(2), event_context(_req(3), daily_quota=False)
    )
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        "insured_absence_without_daily_quota",
        "parental_leave",
        True,
    )


def test_missing_hourly_rate_retains_statutory_pay_but_blocks_the_deduction() -> None:
    """EUR 2158.26 x 13/12 over 30 at 80% for two half-days; no wage deduction."""
    ctx = event_context(_req(3, category=WorkerCategory.IMPIEGATO))
    effect = _handle_hourly_parental(_leave(2, 3), replace(ctx, hourly=HourlyTerms()))
    advance = (D("2158.26") * 13 / 12 / 30 * D(".8")).quantize(D(".01"))
    assert [(i.kind, i.amount) for i in effect.items] == [("maternity_item", advance)]
    (decision,) = effect.decisions
    assert (decision.status, decision.reason_code, decision.inputs["deduction"]) == (
        CalculationStatus.INCOMPLETE,
        "parental_hours_underived",
        D(0),
    )
    (issue,) = (i for i in effect.issues if i.code == "parental_hours_underived")
    assert issue.blocks
    assert issue.capability == "parental_leave"
    (base_issue,) = (i for i in effect.issues if i.fact == "parental_base_pay")
    assert (base_issue.code, base_issue.capability) == (
        "parental_base_pay_unknown",
        "parental_leave",
    )


@pytest.mark.parametrize("effective_from", [None, date(2026, 3, 3)])
def test_abi_clause_does_not_require_a_declaration_of_local_agreement(
    effective_from: date | None,
) -> None:
    """With the ABI rule, silence about a local agreement is not a blocker."""
    req = _req(3, slug="bancari-abi", level="1e2A", category=WorkerCategory.IMPIEGATO)
    ctx = event_context(req)
    leave = _leave(2, 3, average=D("7.5"))
    if effective_from is not None:
        terms = present(ctx.insured)
        clause = present(terms.hourly_clause).model_copy(
            update={"effective_from": effective_from}
        )
        ctx = replace(ctx, insured=replace(terms, hourly_clause=clause))
    effect = _handle_hourly_parental(leave, ctx)
    if effective_from is not None:
        assert [
            (i.code, i.capability, i.blocks)
            for i in effect.issues
            if i.fact == "local_hourly_agreement"
        ] == [("parental_hourly_agreement_unknown", "parental_leave", True)]
        return
    assert not [
        i for i in effect.issues if i.code.startswith("parental_hourly_agreement")
    ]
    with_local = _handle_hourly_parental(
        replace(leave, local_hourly_agreement=True), ctx
    )
    assert [
        (i.code, i.blocks)
        for i in with_local.issues
        if i.code.startswith("parental_hourly_agreement")
    ] == [("parental_hourly_agreement_unmodelled", True)]


@pytest.mark.parametrize("hours", [".99", "1", "1.01", "3.75"])
def test_abi_hourly_minimum(hours: str) -> None:
    """ABI sets a one-hour minimum and a 7.5-hour equivalent day."""
    ctx = event_context(
        _req(3, slug="bancari-abi", level="1e2A", category=WorkerCategory.IMPIEGATO)
    )
    terms = present(ctx.insured)
    leave = replace(_leave(2), hours=(LeaveHours(date(2026, 3, 2), D(hours)),))
    if hours == "3.75":
        with pytest.raises(InvalidInputError, match="must make whole days") as error:
            _handle_hourly_parental(leave, ctx)
        assert (error.value.field, error.value.feature) == (
            "HourlyParentalLeaveEvent.hours",
            "parental_leave",
        )
    if hours == ".99":
        with pytest.raises(InvalidInputError) as error:
            _day_hours(leave, terms)
        assert (error.value.field, error.value.feature) == (
            "HourlyParentalLeaveEvent.hours",
            "parental_leave",
        )
        assert (
            str(error.value) == "the CCNL requires at least 1 hour(s) of leave per day"
        )
    else:
        assert _day_hours(leave, terms) == D("7.5")


def test_abi_complementary_contract_converts_eight_hours_to_one_day() -> None:
    """ABI uses eight hours, rather than 7.5, for complementary activities."""
    req = _req(3, slug="bancari-abi", level="1e2A", category=WorkerCategory.IMPIEGATO)
    ctx = event_context(replace(req, roles=frozenset({"complementary_activity"})))
    effect = _handle_hourly_parental(_leave(2, 3), ctx)
    (advance,) = (i for i in effect.items if isinstance(i, MaternityItem))
    assert advance.absence_days == D(1)


@pytest.mark.parametrize("history", [None, D(0)])
def test_missing_autorimesse_history_withholds_only_the_ccnl_top_up(
    history: Decimal | None,
) -> None:
    """Before any top-up the 30% INPS amount is 2400 x 14/12 / 30 x 30%."""
    leave = replace(
        _leave(2, 3, born=date(2022, 6, 1)),
        protection_ended_on=None,
        parental_base_pay=InpsSicknessBase(D(2400), D(0)),
        topped_up_days_before=history,
    )
    ctx = event_context(
        _req(3, slug="autorimesse-ic35", level="C4", category=WorkerCategory.IMPIEGATO)
    )
    daily = D(2400) * 14 / 12 / 30
    # Autorimesse Art. 68 raises the statutory 30% to 80% for the first 30 days.
    supplement = (daily * (D(".80") - D(".30"))).quantize(D(".01"))
    effect = _handle_hourly_parental(leave, ctx)
    (decision,) = effect.decisions
    assert decision.inputs["indemnity_advanced"] == "yes"
    assert effect.cover is DayCover.INSURER
    assert not [
        i for i in effect.issues if i.code == "insured_absence_ccnl_not_modelled"
    ]
    if history is not None:
        assert [(i.item_id, i.kind) for i in effect.items] == [
            ("evt0_abs", "absence_deduction"),
            ("evt0_inps", "maternity_item"),
            ("evt0_intg", "absence_integration_item"),
        ]
        assert [
            (i.amount, i.absence_days)
            for i in effect.items
            if isinstance(i, (MaternityItem, AbsenceIntegrationItem))
        ] == [(D(28), D(1)), (supplement, D(1))]
        assert decision.inputs["integration"] == supplement
        assert decision.amount == D(28) + supplement
        assert decision.status is CalculationStatus.FINAL
        return
    assert decision.status is CalculationStatus.PROVISIONAL
    assert [
        (i.kind, i.amount) for i in effect.items if i.kind != "absence_deduction"
    ] == [("maternity_item", D(28))]
    assert effect.decisions[0].inputs["integration"] == D(0)
    (issue,) = (i for i in effect.issues if i.code == "parental_top_up_history_unknown")
    assert (issue.capability, issue.cause) == ("parental_leave", IssueCause.FACT)
    assert (issue.fact, issue.status, issue.blocks) == (
        "topped_up_days_before",
        CalculationStatus.INCOMPLETE,
        True,
    )


def test_university_deducts_the_daily_quota_for_the_share_of_day() -> None:
    """Art. 102: three absent hours of a six-hour day take half of EUR 2132.25/30."""
    req = _req(
        3,
        slug="universita-aran",
        level="COLLABORATORE",
        category=WorkerCategory.IMPIEGATO,
    )
    ctx = event_context(req)
    deduction = _deduction(
        _leave(2, average=D(6)),
        (date(2026, 3, 1), date(2026, 3, 31)),
        present(ctx.insured),
        ctx,
    )
    assert deduction == (D("2132.25") / 30 / 2).quantize(D(".01"))


def test_university_scales_the_equivalent_day_for_part_time() -> None:
    """Art. 102: a half-time employee has a three-hour equivalent day, not six."""
    req = replace(
        _req(
            3,
            slug="universita-aran",
            level="COLLABORATORE",
            category=WorkerCategory.IMPIEGATO,
        ),
        weekly_hours=WeeklyHours(D(18)),
        full_time_weekly_hours=WeeklyHours(D(36)),
    )
    assert _day_hours(_leave(2), present(event_context(req).insured)) == D(3)


def test_professional_offices_divide_month_hours_by_statutory_days() -> None:
    """The Studios clause converts 174 monthly hours into 30 equivalent days."""
    req = _req(
        3,
        slug="studi-professionali-confprofessioni",
        level="3",
        category=WorkerCategory.IMPIEGATO,
    )
    ctx = event_context(req)
    terms = present(ctx.insured)
    assert _day_hours(_leave(2), terms) == D("5.8")
    leave = replace(_leave(2), hours=(LeaveHours(date(2026, 3, 2), D(1)),))
    effect = _handle_hourly_parental(leave, ctx)
    (advance,) = (i for i in effect.items if isinstance(i, MaternityItem))
    assert advance.absence_days == D(30) / 174
    assert not [
        i for i in effect.issues if i.code == "parental_hourly_general_criterion"
    ]


def test_unrecorded_ccnl_treatment_keeps_hourly_decision_provisional() -> None:
    """Statutory pay is provisional without a recorded CCNL treatment."""
    ctx = event_context(_req(3, category=WorkerCategory.IMPIEGATO))
    terms = replace(present(ctx.insured), rules=None, hourly_clause=None)
    leave = replace(_leave(2, 3), local_hourly_agreement=False)
    effect = _handle_hourly_parental(leave, replace(ctx, insured=terms))
    (decision,) = effect.decisions
    assert (decision.status, decision.reason_code) == (
        CalculationStatus.PROVISIONAL,
        "statutory_only",
    )
    (issue,) = (
        i for i in effect.issues if i.code == "insured_absence_ccnl_not_modelled"
    )
    assert issue.capability == "parental_leave"
    (notice,) = (
        i for i in effect.issues if i.code == "parental_hourly_general_criterion"
    )
    assert not notice.blocks


@pytest.mark.parametrize("income", [None, D(10000)])
def test_further_hourly_leave_distinguishes_missing_income_from_unpublished_threshold(
    income: Decimal | None,
) -> None:
    """After 90 own and 90 shared days, income and the pension minimum are needed."""
    ctx = event_context(_req(3, category=WorkerCategory.IMPIEGATO))
    terms = present(ctx.insured)
    parental = terms.rates.parental.model_copy(update={"minimum_pension_yearly": {}})
    terms = replace(terms, rates=terms.rates.model_copy(update={"parental": parental}))
    leave = replace(
        _leave(2, 3),
        taken=ParentalLeaveTaken(90, 90, 90),
        individual_income=income,
        local_hourly_agreement=False,
    )
    effect = _handle_hourly_parental(leave, replace(ctx, insured=terms))
    issues = [i for i in effect.issues if i.code == "parental_income_unknown"]
    if income is None:
        assert [(i.fact, i.capability) for i in issues] == [
            ("individual_income", "parental_leave")
        ]
        assert not effect.limitations
    else:
        assert not issues
        assert effect.limitations == ("parental_income_condition",)


def test_unknown_seasonal_payer_notice_belongs_to_parental_leave() -> None:
    """Tourism needs the contract facts to identify who pays the indemnity."""
    req = _req(
        3, slug="turismo-federalberghi", level="4", category=WorkerCategory.IMPIEGATO
    )
    ctx = event_context(replace(req, contract_type=FixedTerm()))
    effect = _handle_hourly_parental(_leave(2, 3), ctx)
    (issue,) = (i for i in effect.issues if i.code == "inps_seasonal_payer_unknown")
    assert (issue.fact, issue.capability, issue.blocks) == (
        "peak_period",
        "parental_leave",
        False,
    )


def test_standard_only_supplement_excludes_single_parent() -> None:
    """The 50% rule excludes enhanced statutory months of a sole parent."""
    leave = replace(_leave(2, 3), single_parent=True, topped_up_days_before=Decimal(0))
    work_rules = load_ccnl("materiali-costruzione-lapidei-confapi").work_rules
    assert work_rules is not None
    assert work_rules.insured_absence is not None
    assert hourly_top_up(
        leave,
        _HALF_DAYS,
        (date(2026, 3, 1), date(2026, 3, 31)),
        Decimal(100),
        work_rules.insured_absence.parental,
        Decimal("0.3"),
        cast("MonthPay", SimpleNamespace(monthly=Decimal(2400))),
    ) == (Decimal(0), Decimal(0))
