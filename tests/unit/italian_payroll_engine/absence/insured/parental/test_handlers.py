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

from italian_payroll_engine import EmployerProfile, Headcount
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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import (
    InpsSicknessBase,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.sickness.term.rules import DailyQuota
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules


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
