"""The parental leave, paid by INPS at its rate on the pay of the month before.

Metalmeccanico Federmeccanica C3 impiegato, 2158.26 EUR a month, daily
quota by 26; February paid 2400.00 with 13 monthly payments a year, so the
RMGG of art. 23 D.Lgs. 151/2001 is (2400 + 2400 / 12) / 30 = 86.666667.
By hand (art. 34 c. 1):

- the whole of March, child born on 1 June 2025, maternity ended on 1
  September 2025 (three months of the couple at 80%), nothing taken: the
  calendar month is one month at 80%, its 31 days paid 86.666667 * 0.80 *
  31 = 2149.33; the whole monthly pay 2158.26 is deducted;
- the same with 80 days already taken, all at 80%: 10 days at 80% and 21
  at 30%, 86.666667 * (8 + 6.3) = 1239.33;
- 2-13 March, child born in 2022 and no maternity end stated: no month at
  80% the birth gives, 12 days at 30%, 86.666667 * 3.6 = 312.00; 11 CCNL
  days deducted, 2158.26 * 11 / 26 = 913.11.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.absence.insured.maternity.holiday.rules import (
    MaternityHoliday,
)
from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
from italian_payroll_engine.absence.insured.parental.handlers import (
    _deducted,
    _handle_parental_leave,
    _top_up_days,
)
from italian_payroll_engine.absence.insured.parental.holiday.rules import (
    covered_parental_holidays,
    parental_holiday_extra,
    parental_holiday_units,
)
from italian_payroll_engine.absence.insured.parental.rules import ParentalDays
from italian_payroll_engine.absence.insured.parental.top_up.rules import (
    ParentalTopUp,
)
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    InpsSicknessBase,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.term.rules import DailyQuota
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx


_PARENTAL = ParentalLeaveEvent(
    date(2026, 3, 9), date(2026, 3, 10), date(2022, 6, 1), ParentalLeaveTaken(0, 0, 0)
)


def test_parental_leave_without_pay_basis_is_blocked() -> None:
    """An unsourced CCNL absence quota prevents both deduction and indemnity."""
    effect = _handle_parental_leave(
        _PARENTAL, event_context(_req(3), daily_quota=False)
    )
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        "insured_absence_without_daily_quota",
        "parental_leave",
        True,
    )


def test_domestic_parental_leave_is_unpaid_even_if_a_prior_wage_is_given() -> None:
    """Domestic art. 25(7) takes two thirtieths in cash and loses board for TFR."""
    event = replace(
        _PARENTAL, parental_base_pay=InpsSicknessBase(Decimal(2400), Decimal(0))
    )
    req = replace(
        _req(3, slug="lavoro-domestico-convivente", level="BS", category=None),
        employer=EmployerProfile(headcount=Headcount(1)),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        weekly_hours=WeeklyHours(Decimal(54)),
        contributable_hours=ContributableHours(Decimal(234)),
    )
    effect = _handle_parental_leave(event, event_context(req))
    cash = (Decimal("1053.39") * 2 / 30).quantize(Decimal(".01"))
    board = Decimal("199.80") * 2 / 30
    assert [(i.kind, i.amount) for i in effect.items] == [("absence_deduction", cash)]
    assert effect.tfr_delta == -cash - board
    assert effect.decisions[0].amount == Decimal(0)


def test_parental_daily_base_falls_back_to_the_current_month() -> None:
    """At 30%, two days use current EUR 2158.26 with the 13th until pay is stated."""
    effect = _handle_parental_leave(
        _PARENTAL, event_context(_req(3, category=WorkerCategory.IMPIEGATO))
    )
    insurer = (Decimal("2158.26") * 13 / 12 / 30 * Decimal(".30") * 2).quantize(
        Decimal(".01")
    )
    assert [(i.kind, i.amount) for i in effect.items if i.kind == "maternity_item"] == [
        ("maternity_item", insurer)
    ]
    (issue,) = (i for i in effect.issues if i.fact == "parental_base_pay")
    assert (issue.code, issue.blocks) == ("parental_base_pay_unknown", True)


def test_standard_rate_supplement_excludes_sole_parent() -> None:
    """The Lapidei clause supplements ordinary parental leave, not sole-parent leave."""
    rules = _insured("materiali-costruzione-lapidei-confapi").parental
    assert rules is not None
    eligible = ParentalDays({_PARENTAL.started_on: Decimal(".30")})
    span = (_PARENTAL.started_on, _PARENTAL.ended_on)
    ordinary = replace(_PARENTAL, topped_up_days_before=0)
    sole = replace(ordinary, single_parent=True)
    assert _top_up_days(ordinary, eligible, span, rules, Decimal(".30")) == [
        _PARENTAL.started_on
    ]
    assert _top_up_days(sole, eligible, span, rules, Decimal(".30")) == []

    enhanced, last = span
    mixed = ParentalDays({enhanced: Decimal(".80"), last: Decimal(".30")})
    assert _top_up_days(ordinary, mixed, span, rules, Decimal(".30")) == [last]


def test_no_leave_days_take_no_quota_or_pay() -> None:
    """An empty leave takes 0 of the 30 daily quotas and 0 of 3000 EUR.

    Art. 34 D.Lgs. 151/2001 compensates leave actually taken, not the
    calendar span of a payroll run without leave days.
    """
    pay = MonthPay(
        MonthlyPayChain(Decimal(3000), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        0,
        Decimal(0),
    )
    assert _deducted(pay, (date(2026, 6, 1), date(2026, 6, 30)), []) == (
        Decimal(0),
        Decimal(0),
    )


def test_ced_optional_may_holiday_with_and_without_target() -> None:
    """May 2026: daily 3000/30 = 100, INPS 30% of 100 = 30.

    May 1 adds 100 - 30 = 70; with no target it adds zero. The
    31-day INPS indemnity is 930 in either case.
    """
    rules = load_ccnl("ced-assoced").work_rules
    assert rules is not None
    assert rules.insured_absence is not None
    maternity = rules.insured_absence.maternity
    assert maternity is not None
    assert maternity.parental_holiday is not None
    first, last = date(2026, 5, 1), date(2026, 5, 31)
    pay = MonthPay(
        MonthlyPayChain(Decimal(3000), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        0,
        Decimal(0),
    )
    rates: dict[date, Decimal | None] = {
        date(2026, 5, day): Decimal("0.30") for day in range(1, 32)
    }
    span = list(rates)
    for target, expected in (
        (None, Decimal(0)),
        (maternity.parental_holiday, Decimal("70.00")),
    ):
        holidays = covered_parental_holidays(target, first, last, None)
        assert parental_holiday_units(holidays, span, rates) == (1 if target else 0)
        assert (
            parental_holiday_extra(
                target,
                first,
                last,
                pay,
                Decimal(100),
                rates,
                [],
                None,
                [],
                None,
                holidays,
            )
            == expected
        )


def _insured(ccnl_id: str) -> InsuredAbsenceRules:
    rules = load_ccnl(ccnl_id).work_rules
    assert rules is not None
    assert rules.insured_absence is not None
    return rules.insured_absence


def test_optional_holiday_offsets_other_pay_and_skips_non_indemnified_days() -> None:
    """May 1: 100 quota - 30 INPS - 20 ordinary top-up = 50.

    With a sixth-month top-up of 80%, the shortfall is 20 instead.
    Without Sundays, Sunday May 3, a holiday outside the span and an
    unindemnified May 2 add nothing; with no other share the May 1
    shortfall is 70.
    """
    rules = load_ccnl("ced-assoced").work_rules
    assert rules is not None
    assert rules.insured_absence is not None
    maternity = rules.insured_absence.maternity
    assert maternity is not None
    with_sundays = maternity.parental_holiday
    assert with_sundays is not None
    target = with_sundays.model_copy(update={"includes_sundays": False})
    may_day = date(2026, 5, 1)
    pay = MonthPay(
        MonthlyPayChain(Decimal(3000), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        0,
        Decimal(0),
    )
    rates: dict[date, Decimal | None] = {
        may_day: Decimal("0.30"),
        date(2026, 5, 2): None,
        date(2026, 5, 3): Decimal("0.30"),
    }
    holidays = frozenset({date(2026, 4, 30), *rates})
    top_up = _insured("autorimesse-ic35").parental
    assert top_up is not None
    top_up = top_up.model_copy(update={"rate": Decimal("0.50")})
    following = _insured("logistica-trasporto-confetra").maternity
    assert following is not None
    following = following.model_copy(update={"next_integration_rate": Decimal("0.80")})
    unset = following.model_copy(update={"next_integration_rate": None})
    for topped, ordinary, sixth, sixth_rule, expected in (
        ([], None, [], None, Decimal("70.00")),
        ([], top_up, [], unset, Decimal("70.00")),
        ([may_day], top_up, [], None, Decimal("50.00")),
        ([], None, [may_day], following, Decimal("20.00")),
        ([], None, [may_day], unset, Decimal("70.00")),
    ):
        assert (
            parental_holiday_extra(
                target,
                may_day,
                date(2026, 5, 3),
                pay,
                Decimal(100),
                rates,
                topped,
                ordinary,
                sixth,
                sixth_rule,
                holidays,
            )
            == expected
        )
    assert parental_holiday_units(holidays, list(rates), rates) == 1
    assert parental_holiday_units(holidays, list(rates), rates, target) == 1
    # CED art. 157 covers the Sundays: May 3 adds 3000/30 - 30 = 70.
    assert parental_holiday_units(holidays, list(rates), rates, with_sundays) == 2
    assert parental_holiday_extra(
        with_sundays,
        may_day,
        date(2026, 5, 3),
        pay,
        Decimal(100),
        rates,
        [],
        None,
        [],
        None,
        holidays,
    ) == Decimal("140.00")


def test_a_rate_of_the_monthly_pay_leaves_the_ratei_out() -> None:
    """40% of 3000 / 30 less 30% of 110: 7; INPS at 80% leaves nothing."""
    rule = ParentalTopUp.model_validate({
        "rate": "0.4",
        "max_days": 30,
        "of_monthly_pay": True,
        "provenance": {"status": "missing"},
    })
    pay = MonthPay(
        MonthlyPayChain(Decimal(3000), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        2,
        Decimal(0),
    )
    of_base = rule.model_copy(update={"of_monthly_pay": False})
    day = date(2026, 3, 2)
    assert (
        rule.due(day, Decimal("0.3"), Decimal(110), pay),
        rule.due(day, Decimal("0.8"), Decimal(110), pay),
        of_base.due(day, Decimal("0.3"), Decimal(110), pay),
    ) == (Decimal(7), Decimal(0), Decimal(11))


_SOURCE = RuleProvenance(status=ProvenanceStatus.MISSING)
_PRIOR_PAY = InpsSicknessBase(Decimal(2400), Decimal(0))


def _clause_context(rules: InsuredAbsenceRules) -> _EventHandlerCtx:
    """Use a EUR 3120 monthly wage on a 26-day divisor with a test clause.

    Returns:
        The built March context with the given treatment and a EUR 120 quota.
    """
    req = replace(
        _req(3, category=WorkerCategory.IMPIEGATO),
        employer=EmployerProfile(headcount=Headcount(50), patron_saint_day="03-10"),
    )
    ctx = event_context(req)
    terms = ctx.insured
    assert terms is not None
    assert terms.pay is not None
    pay = replace(terms.pay, chain=MonthlyPayChain(Decimal(3120), Decimal(0), ()))
    return replace(ctx, insured=replace(terms, rules=rules, pay=pay))


def test_parental_supplements_add_separate_sixth_month_and_local_holiday_shares() -> (
    None
):
    """Sixth month ends March 9; the ordinary top-up starts on the local holiday.

    Art. 23: the prior wage with overtime plus its thirteenth rateo gives
    (3600 + 300)/30; at 30%, INPS pays 39/day. The sixth-month clause caps
    the offset at normal pay, so March 9 adds (50% - 30%) of 3120/30 = 20.80.
    March 10 adds the ordinary monthly-pay top-up 52 - 39 = 13 and the
    holiday remainder 120 - 39 - 13 = 68. The three shares post together.
    """
    last = _PARENTAL.ended_on
    rules = InsuredAbsenceRules(
        parental=ParentalTopUp(
            rate=Decimal(".50"),
            max_days=1,
            valid_from=last,
            only_standard_rate=True,
            of_monthly_pay=True,
            provenance=_SOURCE,
        ),
        maternity=MaternityRules(
            integration_rate=Decimal(1),
            integration_days=150,
            next_integration_rate=Decimal(".50"),
            next_integration_days=30,
            parental_sixth_month=True,
            normal_pay_indemnity=True,
            parental_holiday=MaternityHoliday(
                rate=Decimal(1), includes_patron_saint=True, provenance=_SOURCE
            ),
            provenance=_SOURCE,
        ),
    )
    event = replace(
        _PARENTAL,
        child_born_on=date(2025, 10, 7),
        protection_ended_on=date(2026, 2, 7),
        taken=ParentalLeaveTaken(0, 90, 0),
        parental_base_pay=InpsSicknessBase(Decimal(3600), Decimal(0)),
        topped_up_days_before=0,
    )
    effect = _handle_parental_leave(event, _clause_context(rules))
    assert [
        (item.amount, item.absence_days)
        for item in effect.items
        if item.kind == "absence_integration_item"
    ] == [(Decimal("20.80") + 13 + 68, Decimal(3))]


@pytest.mark.parametrize(
    ("clause", "history", "prolonged", "young_child", "status", "issue_code"),
    [
        ("ordinary", 0, None, False, CalculationStatus.FINAL, None),
        (
            "ordinary",
            None,
            False,
            False,
            CalculationStatus.PROVISIONAL,
            "parental_top_up_history_unknown",
        ),
        ("ordinary", None, True, False, CalculationStatus.FINAL, None),
        ("sixth", None, None, False, CalculationStatus.FINAL, None),
        (
            "sixth",
            None,
            None,
            True,
            CalculationStatus.PROVISIONAL,
            "parental_sixth_month_end_unknown",
        ),
        ("holiday", None, None, False, CalculationStatus.FINAL, None),
        ("none", None, None, False, CalculationStatus.FINAL, None),
        (
            "unrecorded",
            None,
            None,
            False,
            CalculationStatus.PROVISIONAL,
            "insured_absence_ccnl_not_modelled",
        ),
    ],
)
def test_parental_decision_needs_a_recorded_clause_and_its_facts(
    clause: str,
    history: int | None,
    prolonged: bool | None,
    *,
    young_child: bool,
    status: CalculationStatus,
    issue_code: str | None,
) -> None:
    """Only a relevant, recorded clause with its required facts is final."""
    maternity = MaternityRules(
        integration_rate=Decimal(1),
        integration_days=150,
        next_integration_rate=Decimal(".50"),
        next_integration_days=30,
        parental_sixth_month=clause == "sixth",
        parental_holiday=(
            MaternityHoliday(rate=Decimal(1), provenance=_SOURCE)
            if clause == "holiday"
            else None
        ),
        provenance=_SOURCE,
    )
    rules = InsuredAbsenceRules(
        parental=(
            ParentalTopUp(rate=Decimal(".50"), max_days=1, provenance=_SOURCE)
            if clause == "ordinary"
            else None
        ),
        maternity=maternity if clause in {"sixth", "holiday", "unrecorded"} else None,
        parental_none=_SOURCE if clause == "none" else None,
    )
    event = replace(
        _PARENTAL,
        parental_base_pay=_PRIOR_PAY,
        topped_up_days_before=history,
        prolonged=prolonged,
        child_born_on=date(2025, 12, 1) if young_child else _PARENTAL.child_born_on,
        protection_ended_on=None if young_child else date(2022, 9, 1),
        taken=ParentalLeaveTaken(180, 0, 120) if prolonged else _PARENTAL.taken,
    )
    effect = _handle_parental_leave(event, _clause_context(rules))
    (decision,) = effect.decisions
    assert decision.status is status
    assert [(issue.code, issue.capability) for issue in effect.issues] == (
        [] if issue_code is None else [(issue_code, "parental_leave")]
    )


def test_vertical_parental_leave_excludes_weekday_roster_pauses_from_inps() -> None:
    """Mon/Wed/Fri are indemnified: 3 x 30% of (2400 + 200)/30 = 78."""
    event = replace(
        _PARENTAL,
        ended_on=date(2026, 3, 13),
        parental_base_pay=_PRIOR_PAY,
        protection_ended_on=date(2022, 9, 1),
    )
    req = replace(
        _req(3, category=WorkerCategory.IMPIEGATO),
        weekly_hours=WeeklyHours(Decimal(24)),
        full_time_week_days=5,
        work_pattern=WorkPattern(
            weekday_hours=tuple(Decimal(h) for h in (8, 0, 8, 0, 8, 0, 0))
        ),
    )
    effect = _handle_parental_leave(event, event_context(req))
    assert [
        (item.amount, item.absence_days)
        for item in effect.items
        if item.kind == "maternity_item"
    ] == [(Decimal(78), Decimal(3))]


def test_parental_deduction_takes_the_equivalent_week_quota() -> None:
    """Mon/Wed/Fri complete a roster week owing six 26ths, not five."""
    mon, tue, wed, thu, fri, sat = (date(2026, 3, day) for day in range(9, 15))
    pay = MonthPay(
        MonthlyPayChain(Decimal(2600), Decimal(0), ()),
        DailyQuota(
            DailyDivisorMethod.BY_26,
            Decimal(26),
            ordinary_days={mon: (mon, tue), wed: (wed, thu), fri: (fri, sat)},
        ),
        0,
        Decimal(0),
    )
    assert _deducted(pay, (mon, fri), [mon, wed, fri]) == (Decimal(6), Decimal(600))


def test_parental_postings_keep_distinct_ids_for_deduction_and_inps() -> None:
    """The CCNL deduction and the employer's INPS advance have stable ledger links."""
    effect = _handle_parental_leave(
        replace(_PARENTAL, parental_base_pay=_PRIOR_PAY),
        _clause_context(InsuredAbsenceRules(parental_none=_SOURCE)),
    )
    assert [(entry.entry_id, entry.source_item_id) for entry in effect.intents] == [
        ("deduction_evt0_abs", "evt0_abs"),
        ("cash_evt0_inps", "evt0_inps"),
    ]
    assert [item.item_id for item in effect.items] == ["evt0_abs", "evt0_inps"]


def test_parental_seasonal_payer_notice_preserves_the_provisional_advance() -> None:
    """Without a seasonal clause, the employer advances 2 x EUR 26 meanwhile."""
    req = replace(
        _req(3, category=WorkerCategory.IMPIEGATO),
        contract_type=FixedTerm(renewals=0, peak_period=True),
    )
    effect = _handle_parental_leave(
        replace(_PARENTAL, parental_base_pay=_PRIOR_PAY), event_context(req)
    )
    (issue,) = (i for i in effect.issues if i.code == "inps_seasonal_payer_unknown")
    assert (issue.capability, issue.blocks) == ("parental_leave", False)
    (decision,) = effect.decisions
    assert decision.inputs["indemnity_advanced"] == "yes"
    # Split fields are for partial advances; the decision amount carries this one.
    assert decision.amount == Decimal(52)
    assert effect.cover is DayCover.INSURER


@pytest.mark.parametrize(
    ("income", "published", "limitations", "issue_codes"),
    [
        (None, True, (), ("parental_income_unknown",)),
        (Decimal(0), False, ("parental_income_condition",), ()),
        (Decimal(0), True, (), ()),
    ],
)
def test_parental_further_days_distinguish_missing_income_and_pension_data(
    income: Decimal | None,
    *,
    published: bool,
    limitations: tuple[str, ...],
    issue_codes: tuple[str, ...],
) -> None:
    """Beyond own/shared months, the income test needs both art. 34 c. 3 inputs."""
    ctx = _clause_context(InsuredAbsenceRules(parental_none=_SOURCE))
    terms = ctx.insured
    assert terms is not None
    if not published:
        parental = terms.rates.parental.model_copy(
            update={"minimum_pension_yearly": {}}
        )
        ctx = replace(
            ctx,
            insured=replace(
                terms, rates=terms.rates.model_copy(update={"parental": parental})
            ),
        )
    event = replace(
        _PARENTAL,
        taken=ParentalLeaveTaken(90, 0, 90),
        protection_ended_on=date(2022, 9, 1),
        parental_base_pay=_PRIOR_PAY,
        individual_income=income,
        prolonged=False,
    )
    effect = _handle_parental_leave(event, ctx)
    assert effect.limitations == limitations
    assert [(i.code, i.capability) for i in effect.issues] == [
        (code, "parental_leave") for code in issue_codes
    ]


def test_parental_leave_outside_the_run_names_its_capability() -> None:
    """A March event cannot be paid by the April run."""
    with pytest.raises(InvalidInputError) as raised:
        _handle_parental_leave(_PARENTAL, event_context(_req(4)))
    assert (raised.value.field, raised.value.feature) == (
        "ParentalLeaveEvent",
        "parental_leave",
    )


def test_parental_uncertain_cohort_reports_the_missing_protection_end() -> None:
    """A child born in 2022 could qualify if protected leave ended in 2023."""
    effect = _handle_parental_leave(
        replace(_PARENTAL, parental_base_pay=_PRIOR_PAY),
        _clause_context(InsuredAbsenceRules(parental_none=_SOURCE)),
    )
    (issue,) = effect.issues
    assert (issue.code, issue.fact, issue.status) == (
        "parental_protection_end_unknown",
        "protection_ended_on",
        CalculationStatus.PROVISIONAL,
    )


@pytest.mark.parametrize(
    ("month", "before", "paid", "days"),
    [(8, 50, "993.46", 31), (9, 70, "371.91", 19), (9, 120, None, 0)],
    ids=["both-months", "earlier-month", "used"],
)
def test_the_company_months_after_the_top_up(
    month: int, before: int, paid: str | None, days: int
) -> None:
    """Poste art. 43 IX B: August and September 2026, past the months of the law.

    August, 1,906.42: ten days at 80% of 2,224.16 / 30, 593.11, then 21 at 30%
    of 1,906.42 / 30, 400.35.  September, 1,957.42: with 70 days before and the
    31 of August, 19 are left of the 120, at 19.5742 a day.
    """
    event = ParentalLeaveEvent(
        date(2026, 8, 1),
        date(2026, 9, 30),
        date(2024, 5, 1),
        ParentalLeaveTaken(own_days=90, enhanced_days=60, shared_days=90),
        topped_up_days_before=before,
        individual_income=Decimal(30_000),
    )
    effect = _handle_parental_leave(
        event, event_context(_req(month, slug="poste-italiane-k700", level="C"))
    )

    found = [
        (i.amount, i.absence_days)
        for i in effect.items
        if i.kind == "absence_integration_item"
    ]
    assert found == ([] if paid is None else [(Decimal(paid), Decimal(days))])
