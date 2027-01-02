"""Monthly postings and decisions for maternity leave and work injury."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.handlers import (
    _handle_maternity_leave,
    _handle_work_injury,
)
from italian_payroll_engine.absence.insured.injury.fund.models import DirectFundOffset
from italian_payroll_engine.absence.insured.injury.hourly.rules import (
    HourlyInjuryBand,
    HourlyInjuryIntegration,
)
from italian_payroll_engine.absence.insured.injury.models import (
    InjuryIntegrationBand,
    InjuryRules,
)
from italian_payroll_engine.absence.insured.maternity.holiday.rules import (
    MaternityHoliday,
)
from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
from italian_payroll_engine.absence.insured.payer.models import InjuryAdvanceShare
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.term.models import FixedTermInjury
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.events import MaternityLeaveEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.models import WorkInjuryItem
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.sickness.holiday.models import SicknessHoliday
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


@pytest.mark.parametrize("capability", ["maternity_leave", "workplace_injury"])
def test_no_daily_quota_blocks_the_insured_days(capability: str) -> None:
    """Without a CCNL quota both handlers block and leave earnings unchanged."""
    ctx: _EventHandlerCtx = event_context(_req(3), daily_quota=False)
    day = date(2026, 3, 10)
    effect: EventEffect = (
        _handle_maternity_leave(MaternityLeaveEvent(day, day), ctx)
        if capability == "maternity_leave"
        else _handle_work_injury(WorkInjuryEvent(day, day), ctx)
    )
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        "insured_absence_without_daily_quota",
        capability,
        True,
    )


_D = Decimal
_MONDAY = date(2026, 3, 9)
_FRIDAY = date(2026, 3, 13)
_DOC = SourceDocument(
    document_id="example-terms", title="Example terms", kind=SourceKind.ALTRO
)
_LEAVE_SOURCE = SourceLocation(source_document=_DOC, section="Maternity")
_INJURY_SOURCE = SourceLocation(source_document=_DOC, section="Injury")
_PROVENANCE = RuleProvenance(status=ProvenanceStatus.MISSING)
_LEAVE_PROVENANCE = RuleProvenance(
    status=ProvenanceStatus.DERIVED, location=_LEAVE_SOURCE
)
_INJURY_PROVENANCE = RuleProvenance(
    status=ProvenanceStatus.DERIVED, location=_INJURY_SOURCE
)
_PAY = MonthPay(
    MonthlyPayChain(_D(3000), _D(0), ()),
    DailyQuota(DailyDivisorMethod.BY_30, _D(30)),
    extra_months=0,
    employee_rate=_D(0),
)
# Prior ordinary pay: €2500 / 25 days; thirteenth: €3000 / 12 / 25.
_BASE = InpsSicknessBase(_D(2500), _D(0), paid_days=25, full_month_pay=_D(3000))


def _context(
    rules: InsuredAbsenceRules | None, request: PeriodCalculationRequest | None = None
) -> _EventHandlerCtx:
    """Build a real run context with hand-valued pay and example clauses.

    Returns:
        The event context with a €100 quota and a €100 unadjusted insurer basis.
    """
    ctx = event_context(_req(3) if request is None else request)
    terms = present(ctx.insured)
    injury = None if rules is None else rules.injury
    source_clause = None if rules is None else rules.maternity or injury
    return replace(
        ctx,
        insured=replace(
            terms,
            rules=rules,
            pay=_PAY,
            hourly_divisor=_D(200),
            weekly_hours=_D(40),
            monthly_payments=TimeSeries(
                periods=(
                    ValidityPeriod(
                        valid_from=date(2025, 1, 1),
                        valid_until=None,
                        value=_D(13),
                    ),
                )
            ),
            source=None if source_clause is None else source_clause.provenance.location,
            injury_source=None if injury is None else injury.provenance.location,
        ),
    )


def test_maternity_withholds_the_extra_month_share_from_the_top_up() -> None:
    """€110 prior daily base times 80%: post €88, offset €80 and accrue €8."""
    maternity = MaternityRules(
        integration_rate=_D(1),
        integration_months=5,
        extra_months_withheld=True,
        integration_categories=(WorkerCategory.OPERAIO,),
        provenance=_LEAVE_PROVENANCE,
    )
    effect = _handle_maternity_leave(
        MaternityLeaveEvent(_MONDAY, _MONDAY, _BASE),
        _context(InsuredAbsenceRules(maternity=maternity)),
    )

    assert [(item.item_id, item.amount) for item in effect.items] == [
        ("evt0_abs", _D(100)),
        ("evt0_inps", _D(88)),
        ("evt0_intg", _D(20)),
    ]
    assert effect.intents[0].account == AccountKind.EMPLOYEE_DEDUCTIONS
    assert effect.insurer_ratei == _D(8)
    assert effect.cover is DayCover.INSURER
    (decision,) = effect.decisions
    assert decision.source == _LEAVE_SOURCE
    assert decision.amount == _D(108)
    assert decision.inputs["indemnity_advanced"] == "yes"
    assert decision.status is CalculationStatus.FINAL
    (notice,) = effect.issues
    assert (notice.code, notice.blocks) == ("maternity_first_day_assumed", False)


@pytest.mark.parametrize(
    ("long_absence", "integration", "notices"),
    [
        (None, 12, ["maternity_absence_after_birth_assumed"]),
        (False, 12, []),
        (True, 0, []),
    ],
)
def test_maternity_tops_up_a_short_absence_after_the_birth(
    *, long_absence: bool | None, integration: int, notices: list[str]
) -> None:
    """€88 of INPS to €100, unless the absence is past the limit of the CCNL."""
    maternity = MaternityRules(
        integration_rate=_D(1),
        integration_days=150,
        longest_absence_after_birth=7,
        provenance=_PROVENANCE,
    )
    event = MaternityLeaveEvent(
        _MONDAY, _MONDAY, _BASE, long_absence_after_birth=long_absence
    )
    effect = _handle_maternity_leave(
        event, _context(InsuredAbsenceRules(maternity=maternity))
    )

    assert effect.decisions[0].inputs["integration"] == _D(integration)
    assert [issue.code for issue in effect.issues] == notices


def test_maternity_offsets_only_the_stated_normal_pay() -> None:
    """Prior pay was €4000 over 25 days; offset only 80% of €3000/25."""
    maternity = MaternityRules(
        integration_rate=_D(1),
        integration_days=150,
        normal_pay_indemnity=True,
        provenance=_PROVENANCE,
    )
    base = InpsSicknessBase(_D(4000), _D(0), paid_days=25)
    effect = _handle_maternity_leave(
        MaternityLeaveEvent(_MONDAY, _MONDAY, base),
        _context(InsuredAbsenceRules(maternity=maternity)),
    )

    assert effect.decisions[0].inputs["integration"] == _D(4)


def test_maternity_category_is_needed_on_the_last_eligible_day() -> None:
    """A two-day top-up counted from Sunday can still pay Monday, not Tuesday."""
    maternity = MaternityRules(
        integration_rate=_D(1),
        integration_days=2,
        integration_categories=(WorkerCategory.OPERAIO,),
        provenance=_PROVENANCE,
    )
    ctx = _context(InsuredAbsenceRules(maternity=maternity), _req(3, category=None))
    ctx = replace(ctx, insured=replace(present(ctx.insured), category=None))
    event = MaternityLeaveEvent(
        _MONDAY, date(2026, 3, 10), first_day_of_leave=date(2026, 3, 8)
    )

    effect = _handle_maternity_leave(event, ctx)

    assert any(issue.code == "maternity_category_unknown" for issue in effect.issues)


def test_maternity_tops_up_a_patron_day_for_the_covered_category() -> None:
    """The local holiday reaches €100 from €88 INPS without an ordinary top-up."""
    holiday = MaternityHoliday(
        rate=_D(1),
        includes_patron_saint=True,
        categories=(WorkerCategory.OPERAIO,),
        provenance=_PROVENANCE,
    )
    request = _req(3)
    request = replace(
        request, employer=replace(request.employer, patron_saint_day="03-09")
    )
    ctx = _context(
        InsuredAbsenceRules(
            maternity=MaternityRules(
                holiday=holiday,
                provenance=_PROVENANCE,
            )
        ),
        request,
    )

    effect = _handle_maternity_leave(MaternityLeaveEvent(_MONDAY, _MONDAY, _BASE), ctx)

    assert effect.decisions[0].inputs["integration"] == _D(12)


@pytest.mark.parametrize(
    ("rules", "status", "reason", "advance", "amount"),
    [
        (None, CalculationStatus.PROVISIONAL, "statutory_only", "yes", 88),
        (
            InsuredAbsenceRules(inps_pays_directly=_PROVENANCE),
            CalculationStatus.FINAL,
            "ccnl_treatment_applied",
            "no",
            0,
        ),
    ],
    ids=["statutory-advance", "direct-payment"],
)
def test_maternity_without_a_top_up_distinguishes_direct_inps_payment(
    rules: InsuredAbsenceRules | None,
    status: CalculationStatus,
    reason: str,
    advance: str,
    amount: int,
) -> None:
    """Statutory maternity is provisional unless the CCNL specifies direct INPS pay."""
    effect = _handle_maternity_leave(
        MaternityLeaveEvent(_MONDAY, _MONDAY, _BASE),
        _context(rules),
    )

    (decision,) = effect.decisions
    assert (decision.status, decision.reason_code, decision.amount) == (
        status,
        reason,
        _D(amount),
    )
    assert decision.inputs["indemnity_advanced"] == advance
    assert [(issue.code, issue.capability) for issue in effect.issues] == (
        [("insured_absence_ccnl_not_modelled", "maternity_leave")]
        if rules is None
        else []
    )
    assert [item.amount for item in effect.items if item.kind == "maternity_item"] == (
        [_D(88)] if rules is None else []
    )


def test_maternity_reports_the_base_and_payer_under_its_own_capability() -> None:
    """An unknown prior base and undetermined seasonal payer stay with maternity."""
    request = replace(_req(3), contract_type=FixedTerm(peak_period=True))
    ctx = _context(None, request)

    effect = _handle_maternity_leave(MaternityLeaveEvent(_MONDAY, _MONDAY), ctx)

    assert {(issue.code, issue.capability) for issue in effect.issues} >= {
        ("maternity_base_pay_unknown", "maternity_leave"),
        ("inps_seasonal_payer_unknown", "maternity_leave"),
    }


def test_injury_posts_waiting_pay_top_up_and_only_the_agreed_advance() -> None:
    """Three €100 waiting days; €60 INAIL with half advanced and €40 top-up."""
    rule = InjuryRules(
        insurer_daily_divisor=30,
        carenza_rate=_D(1),
        integration_bands=(
            InjuryIntegrationBand(day_from=4, rate=_D(1)),
            InjuryIntegrationBand(day_from=5, rate=_D(0)),
        ),
        advanced=True,
        advanced_shares=(InjuryAdvanceShare(day_from=1, share=_D("0.5")),),
        provenance=_INJURY_PROVENANCE,
    )
    maternity = MaternityRules(provenance=_LEAVE_PROVENANCE)
    effect = _handle_work_injury(
        WorkInjuryEvent(_MONDAY, date(2026, 3, 14)),
        _context(InsuredAbsenceRules(injury=rule, maternity=maternity)),
    )

    assert [(item.item_id, item.amount) for item in effect.items] == [
        ("evt0_abs", _D(500)),
        ("evt0_crnz", _D(300)),
        ("evt0_inail", _D(30)),
        ("evt0_intg", _D(40)),
    ]
    advance = effect.items[2]
    assert isinstance(advance, WorkInjuryItem)
    assert advance.absence_days == _D(1)
    assert effect.intents[0].account == AccountKind.EMPLOYEE_DEDUCTIONS
    assert effect.cover is DayCover.INSURER
    (decision,) = effect.decisions
    assert decision.status is CalculationStatus.FINAL
    assert decision.source == _INJURY_SOURCE
    assert decision.inputs["carenza"] == _D(300)
    assert decision.inputs["indemnity_advanced_amount"] == _D(30)
    assert decision.inputs["indemnity_paid_by_insurer"] == _D(90)
    assert decision.amount == _D(370)
    assert not effect.issues


def test_injury_without_a_clause_pays_statutory_waiting_days() -> None:
    """Three waiting days at 60%; the first INAIL day is paid directly."""
    effect = _handle_work_injury(WorkInjuryEvent(_MONDAY, _FRIDAY), _context(None))

    (decision,) = effect.decisions
    assert decision.status is CalculationStatus.PROVISIONAL
    assert decision.reason_code == "statutory_only"
    assert decision.amount == _D(180)
    assert decision.inputs["indemnity"] == _D(60)
    assert decision.inputs["indemnity_advanced"] == "no"
    (issue,) = effect.issues
    assert (issue.code, issue.capability) == (
        "insured_absence_ccnl_not_modelled",
        "workplace_injury",
    )


@pytest.mark.parametrize("insured", [False, True], ids=["waiting", "first-insured-day"])
def test_injury_reports_a_fund_decision_missing_on_an_insured_day(
    insured: bool,
) -> None:
    """An active fund asks for its payment decision only after carenza ends."""
    rule = InjuryRules(
        direct_fund_offset=DirectFundOffset(
            effective_from=_MONDAY,
            daily_cap=_D(10),
            target_share=_D("0.8"),
            annual_days=60,
            surgery_annual_days=180,
            provenance=_PROVENANCE,
        ),
        provenance=_PROVENANCE,
    )
    last = _FRIDAY if insured else date(2026, 3, 12)
    effect = _handle_work_injury(
        WorkInjuryEvent(_MONDAY, last),
        _context(InsuredAbsenceRules(injury=rule)),
    )

    assert [
        (issue.code, issue.capability, issue.blocks) for issue in effect.issues
    ] == (
        [("injury_direct_fund_unstated", "workplace_injury", False)] if insured else []
    )


def test_injury_keeps_the_open_band_and_uncertified_insurer_basis_visible() -> None:
    """The reached CCNL band and the estimated INAIL basis are provisional."""
    rule = InjuryRules(
        integration_bands=(
            InjuryIntegrationBand(
                day_from=4, rate=_D(1), open_point="Unsettled top-up"
            ),
        ),
        insurer_net_basis=True,
        provenance=_PROVENANCE,
    )
    effect = _handle_work_injury(
        WorkInjuryEvent(_MONDAY, _FRIDAY),
        _context(InsuredAbsenceRules(injury=rule)),
    )

    assert {(issue.code, issue.status) for issue in effect.issues} == {
        ("injury_top_up_open", CalculationStatus.PROVISIONAL),
        ("injury_insurer_net_basis_unknown", CalculationStatus.PROVISIONAL),
    }


@pytest.mark.parametrize("probation_until", [None, _MONDAY], ids=["unknown", "ongoing"])
def test_injury_reports_probation_and_whether_inail_pays_directly(
    probation_until: date | None,
) -> None:
    """The advance is conditional on probation ending before the injury."""
    rule = InjuryRules(
        after_probation="everyone", advanced=True, provenance=_PROVENANCE
    )
    request = replace(
        _req(3),
        employment_period=EmploymentPeriod(
            date(2026, 3, 1),
            None,
            probation_until=probation_until,
        ),
    )
    effect = _handle_work_injury(
        WorkInjuryEvent(_MONDAY, _FRIDAY),
        _context(InsuredAbsenceRules(injury=rule), request),
    )

    (issue,) = effect.issues
    assert issue.code == (
        "injury_probation_unknown"
        if probation_until is None
        else "injury_indemnity_paid_by_inail"
    )


@pytest.mark.parametrize("streak", [None, 31], ids=["uncertified", "certified"])
def test_fixed_term_injury_counts_percentages_and_asks_for_missing_history(
    streak: int | None,
) -> None:
    """20% hourly percentages raise €100 to €120 before the 60% INAIL rate."""
    rule = InjuryRules(
        integration_bands=(
            InjuryIntegrationBand(day_from=4, rate=_D(1)),
            InjuryIntegrationBand(day_from=100, rate=_D(0)),
        ),
        fixed_term=FixedTermInjury(
            from_day=1, annual_max_days=45, continuous_work_days=31
        ),
        provenance=_PROVENANCE,
    )
    request = replace(
        _req(3),
        contract_type=FixedTerm(naspi_exclusion=NaspiExclusion.NONE, peak_period=False),
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
    )
    ctx = _context(InsuredAbsenceRules(injury=rule), request)
    ctx = replace(ctx, insured=replace(present(ctx.insured), percentages=_D("0.2")))
    effect = _handle_work_injury(
        WorkInjuryEvent(_MONDAY, _FRIDAY, continuous_work_days_before=streak), ctx
    )

    assert effect.decisions[0].inputs["indemnity"] == _D(72)
    assert effect.decisions[0].inputs["integration"] == (
        _D(0) if streak is None else _D(28)
    )
    assert {issue.code for issue in effect.issues} == {
        "injury_work_streak_unknown"
        if streak is None
        else "injury_top_up_days_unknown",
    }


def test_injury_separates_the_advanced_ratei_and_ferie() -> None:
    """On one covered INAIL day, 60% of €10 ratei and €5 ferie are withheld."""
    rule = InjuryRules(
        integration_rate=_D(1),
        advanced=True,
        extra_months_withheld=True,
        provenance=_PROVENANCE,
    )
    effect = _handle_work_injury(
        WorkInjuryEvent(
            _MONDAY, _FRIDAY, inail_extra_months_pay=_D(10), inail_ferie_pay=_D(5)
        ),
        _context(InsuredAbsenceRules(injury=rule)),
    )

    assert {
        item.item_id: item.amount
        for item in effect.items
        if item.kind == "work_injury_item"
    } == {
        "evt0_inail": _D(60),
        "evt0_inail_ratei": _D(6),
        "evt0_inail_ferie": _D(3),
    }
    assert (effect.insurer_ratei, effect.insurer_ferie) == (_D(6), _D(3))


def test_injury_tops_up_the_local_holiday_for_the_covered_category() -> None:
    """The first INAIL day is the patron holiday: €60 INAIL plus €40 from work."""
    holiday = SicknessHoliday(
        rate=_D(1),
        includes_patron_saint=True,
        categories=(WorkerCategory.OPERAIO,),
        provenance=_PROVENANCE,
    )
    rule = InjuryRules(holiday=holiday, provenance=_PROVENANCE)
    request = _req(3)
    request = replace(
        request, employer=replace(request.employer, patron_saint_day="03-13")
    )

    effect = _handle_work_injury(
        WorkInjuryEvent(_MONDAY, _FRIDAY),
        _context(InsuredAbsenceRules(injury=rule), request),
    )

    assert effect.decisions[0].inputs["integration"] == _D(40)


def test_an_injury_holiday_already_paid_in_full_does_not_need_the_category() -> None:
    """The patron holiday is the third waiting day and carenza already pays it."""
    holiday = SicknessHoliday(
        rate=_D(1),
        includes_patron_saint=True,
        categories=(WorkerCategory.OPERAIO,),
        provenance=_PROVENANCE,
    )
    rule = InjuryRules(holiday=holiday, carenza_rate=_D(1), provenance=_PROVENANCE)
    request = _req(3, category=None)
    request = replace(
        request, employer=replace(request.employer, patron_saint_day="03-12")
    )
    ctx = _context(InsuredAbsenceRules(injury=rule), request)
    ctx = replace(ctx, insured=replace(present(ctx.insured), category=None))

    effect = _handle_work_injury(WorkInjuryEvent(_MONDAY, _FRIDAY), ctx)

    assert not effect.issues


def test_injury_tops_up_a_sunday_holiday_on_a_normal_workday() -> None:
    """With Monday rest, Sunday is a workday: €100 holiday less €60 INAIL."""
    holiday = SicknessHoliday(rate=_D(1), provenance=_PROVENANCE)
    rule = InjuryRules(holiday=holiday, provenance=_PROVENANCE)
    request = replace(_req(11), weekly_rest_day=Weekday.MONDAY)
    ctx = _context(InsuredAbsenceRules(injury=rule), request)
    sunday = date(2026, 11, 1)
    ctx = replace(
        ctx,
        insured=replace(
            present(ctx.insured),
            sunday_holidays=frozenset({sunday}),
            pay=replace(_PAY, quota=replace(_PAY.quota, rest_day=0)),
        ),
    )

    effect = _handle_work_injury(WorkInjuryEvent(date(2026, 10, 28), sunday), ctx)

    assert effect.decisions[0].inputs["integration"] == _D(40)


def test_hourly_injury_treatment_and_accruals_stop_at_the_disease_limit() -> None:
    """CNA Art. 28 accruals include injury day and two days of carenza, not three."""
    request = replace(
        _req(3, slug="edilizia-artigianato-cna", level="3"),
        ordinary_hours_worked=ContributableHours(_D(8)),
    )
    rule = InjuryRules(
        hourly_integration=HourlyInjuryIntegration(
            standard_weekly_hours=_D(35),
            week_days=7,
            disease_days=3,
            bands=(HourlyInjuryBand(day_from=1, coefficient=_D("0.5")),),
        ),
        provenance=_PROVENANCE,
    )
    ctx = _context(InsuredAbsenceRules(injury=rule), request)
    ctx = replace(ctx, insured=replace(present(ctx.insured), hourly_chain=_PAY.chain))
    effect = _handle_work_injury(
        WorkInjuryEvent(_MONDAY, _FRIDAY, disease_days_before=0), ctx
    )

    # Two days at €15/hour x 35/7 hours x 0.5.
    assert effect.decisions[0].inputs["integration"] == _D(75)
    # The contractual accrual base is 8 x (1426.72 + 517.85) / 173 per day.
    # Apply 4.95% on day zero and 2.97% on the next two days.
    assert {
        item.item_id: item.amount
        for item in effect.items
        if "riposi_annui" in item.item_id
    } == {
        "evt0_riposi_annui_injury0": _D("4.45"),
        "evt0_riposi_annui_injury1": _D("5.34"),
    }
