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

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.absence.insured.parental.handlers import (
    _deducted,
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
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    InpsSicknessBase,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.sickness.term.rules import DailyQuota

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 1, 1)
_FEBRUARY = InpsSicknessBase(Decimal(2400), Decimal(0))
_BORN = date(2025, 6, 1)
_MATERNITY_END = date(2025, 9, 1)
_NOTHING = ParentalLeaveTaken(0, 0, 0)


def _march(
    taken: ParentalLeaveTaken = _NOTHING,
    *,
    base: InpsSicknessBase | None = _FEBRUARY,
) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        date(2026, 3, 1),
        date(2026, 3, 31),
        _BORN,
        taken,
        _MATERNITY_END,
        parental_base_pay=base,
    )


def _run(
    *events: WorkEvent,
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
    ccnl_id: str = "metalmeccanico-federmeccanica",
    level_code: str = "C3",
    year: int = 2026,
    month: int = 3,
    work_pattern: WorkPattern | None = None,
    roles: frozenset[str] | None = None,
) -> PeriodResult:
    """Return March 2026 with ``events``.

    Returns:
        The result of the run.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level_code,
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                work_pattern=work_pattern,
                roles=roles,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _amounts(result: PeriodResult) -> dict[str, tuple[str, Decimal]]:
    return {
        i.kind: (i.item_id.rsplit("_", 1)[-1], i.amount)
        for i in result.pay_items
        if "_evt" in i.item_id
    }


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


def test_vertical_leave_excludes_contractual_pauses_from_the_run() -> None:
    """INPS circ. 130/2026 §6: 1-7 June has Mon-Wed leave, not Thu-Sun.

    Three covered days at 30% of (2400 + 2400/12)/30 = 86.666667
    amount to 3 * 26 = 78 EUR; a seven-day calendar leave would pay 182.
    The child's 2022 birth makes the statutory rate 30%, not 80%.
    """
    pattern = WorkPattern(weekday_hours=tuple(map(Decimal, (8, 8, 8, 0, 0, 0, 0))))
    leave = ParentalLeaveEvent(
        date(2026, 6, 1),
        date(2026, 6, 7),
        date(2022, 1, 1),
        _NOTHING,
        parental_base_pay=_FEBRUARY,
    )
    result = _run(leave, month=6, work_pattern=pattern)
    assert _amounts(result)["maternity_item"] == ("inps", Decimal("78.00"))
    (item,) = (i for i in result.pay_items if i.kind == "maternity_item")
    assert item.absence_days == Decimal(3)


def test_autoscuole_top_up_uses_monthly_pay_not_the_inps_base() -> None:
    """Autoscuole art. 24 c. 6: 40% of monthly pay less the INPS share.

    Level 4 pays 1057.07 + 442.41 + 10.33 = 1509.81 a month.
    Art. 23 base from the preceding month is (1000 + 2*1000/12)/30
    with 14 monthly payments; at 30% INPS pays 11.666667/day.
    Ten of the first thirty days receive
    10 * (0.40 * 1509.81/30 - 11.666667) = 84.64 EUR.
    """
    leave = ParentalLeaveEvent(
        date(2026, 3, 1),
        date(2026, 3, 10),
        date(2022, 1, 1),
        _NOTHING,
        parental_base_pay=InpsSicknessBase(Decimal(1000), Decimal(0)),
        topped_up_days_before=0,
    )
    result = _run(leave, ccnl_id="autoscuole-unasca", level_code="4")
    assert _amounts(result)["absence_integration_item"] == (
        "intg",
        Decimal("84.64"),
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


def test_ced_optional_may_holiday_is_posted_in_the_run() -> None:
    """May 2026: 31 INPS days at 31.1111 = 964.44.

    May 1 adds 71.60 - 31.1111 = 40.49; before the optional holiday
    target the employer posted no integration.
    """
    leave = ParentalLeaveEvent(
        date(2026, 5, 1),
        date(2026, 5, 31),
        _BORN,
        _NOTHING,
        _MATERNITY_END,
        parental_base_pay=InpsSicknessBase(Decimal(1000), Decimal(0)),
    )
    result = _run(leave, ccnl_id="ced-assoced", level_code="3", month=5)
    assert _amounts(result)["maternity_item"] == ("inps", Decimal("964.44"))
    assert _amounts(result)["absence_integration_item"] == ("intg", Decimal("40.49"))


def _limitations(result: PeriodResult) -> set[str]:
    """Return the parental limitations of the run but the extra-month one.

    Returns:
        Their ids; no run on leave has ``parental_extra_month_share``.
    """
    ids = {lim.id for lim in result.limitations if lim.id.startswith("parental")}
    assert "parental_extra_month_share" not in ids
    return ids


def test_a_whole_month_at_80_percent() -> None:
    """A calendar month is one month: its 31 days are paid at 80%."""
    result = _run(_march())

    assert _amounts(result) == {
        "absence_deduction": ("abs", Decimal("2158.26")),
        "maternity_item": ("inps", Decimal("2149.33")),
    }
    (decision,) = (d for d in result.decisions if d.capability == "parental_leave")
    assert (decision.amount, decision.status) == (Decimal("2149.33"), "provisional")
    (item,) = (i for i in result.pay_items if i.kind == "maternity_item")
    assert item.absence_days == Decimal(31)
    assert ("insured_absence_ccnl_not_modelled", "parental_leave") in {
        (i.code, i.capability) for i in result.issues
    }
    assert _limitations(result) == set()
    assert "inps_minimum_base_undetermined" not in {i.code for i in result.issues}


def test_the_80_percent_months_run_out_inside_the_month() -> None:
    """The last 10 days at 80%, then the shared months at 30%."""
    result = _run(_march(ParentalLeaveTaken(80, 80, 0)))

    assert _amounts(result)["maternity_item"] == ("inps", Decimal("1239.33"))
    assert _limitations(result) == set()


def test_the_days_beyond_the_indemnified_months_need_the_income() -> None:
    """Art. 34 c. 3: without the parent's income the fact is missing."""
    result = _run(_march(ParentalLeaveTaken(90, 90, 90)))

    assert "maternity_item" not in _amounts(result)
    assert _limitations(result) == set()
    (issue,) = (i for i in result.issues if i.code == "parental_income_unknown")
    assert (issue.capability, issue.fact) == ("parental_leave", "individual_income")


@pytest.mark.parametrize(
    ("income", "paid"),
    [("19885.12", True), ("19885.13", False)],
)
def test_the_days_beyond_are_paid_30_percent_below_the_threshold(
    income: str, paid: bool
) -> None:
    """2.5 times the 2026 minimum of 7954.05 (INPS circ. 153/2025) is 19885.125."""
    beyond = replace(
        _march(ParentalLeaveTaken(90, 90, 90)), individual_income=Decimal(income)
    )
    shared = _run(_march(ParentalLeaveTaken(90, 90, 0)))

    result = _run(beyond)

    expected = _amounts(shared)["maternity_item"] if paid else None
    assert _amounts(result).get("maternity_item") == expected
    assert _limitations(result) == set()
    assert "parental_income_unknown" not in {i.code for i in result.issues}


def test_a_year_without_its_minimum_keeps_the_limitation() -> None:
    """2027: the INPS has not published the minimum yet, the days stay unpaid."""
    leave = ParentalLeaveEvent(
        date(2027, 3, 1),
        date(2027, 3, 31),
        _BORN,
        ParentalLeaveTaken(90, 90, 90),
        _MATERNITY_END,
        parental_base_pay=_FEBRUARY,
        individual_income=Decimal(10000),
    )

    result = _run(leave, year=2027)

    assert "maternity_item" not in _amounts(result)
    assert _limitations(result) == {"parental_income_condition"}
    assert "parental_income_unknown" not in {i.code for i in result.issues}


def test_an_unstated_end_of_the_maternity_leave_is_a_missing_fact() -> None:
    """Born in 2022: only a late end of the maternity gives 80% months."""
    leave = ParentalLeaveEvent(
        date(2026, 3, 2),
        date(2026, 3, 13),
        date(2022, 6, 1),
        _NOTHING,
        parental_base_pay=_FEBRUARY,
    )

    result = _run(leave)

    assert _amounts(result) == {
        "absence_deduction": ("abs", Decimal("913.11")),
        "maternity_item": ("inps", Decimal("312.00")),
    }
    assert ("missing_fact", "protection_ended_on") in {
        (b.code, b.detail) for b in result.blockers
    }
    (issue,) = (i for i in result.issues if i.code == "parental_protection_end_unknown")
    assert (issue.capability, issue.fact) == ("parental_leave", "protection_ended_on")


def test_without_the_pay_before_a_fact_is_missing() -> None:
    """The base is a fact of the payroll history: its absence blocks."""
    result = _run(_march(base=None))

    (issue,) = (i for i in result.issues if i.code == "parental_base_pay_unknown")
    assert (issue.capability, issue.fact) == ("parental_leave", "parental_base_pay")
    assert "ParentalLeaveEvent.parental_base_pay" in issue.message
    # The pay of the run: (2158.26 + 2158.26 / 12) / 30 * 0.80 * 31 = 1932.84.
    assert _amounts(result)["maternity_item"] == ("inps", Decimal("1932.84"))


def test_an_operaio_without_the_pay_before_has_a_missing_fact() -> None:
    """His base is the sickness base of the month before: not stated, missing."""
    result = _run(_march(), category=WorkerCategory.OPERAIO)

    assert "parental_daily_base" not in _limitations(result)
    assert any(i.code.endswith("_base_pay_unknown") for i in result.issues)


def test_the_leave_keeps_the_13th_and_the_leave_accrual_not_the_tfr() -> None:
    """Art. 34 c. 5; art. 2120 c. 3 c.c. keeps no parental leave in the TFR."""
    worked, away = _run(), _run(_march())

    assert away.extra_months == worked.extra_months
    assert away.closing_state.accrual.leave == worked.closing_state.accrual.leave
    (tfr,) = (d.amount for d in away.decisions if d.capability == "tfr")
    assert tfr == Decimal(0)


def test_autorimesse_forty_days_cap_and_later_run() -> None:
    """At 93.333333/day: 30 * (80%-30%) = 1400; nine April days add zero."""
    leave = ParentalLeaveEvent(
        date(2026, 3, 1),
        date(2026, 4, 9),
        date(2022, 1, 1),
        _NOTHING,
        parental_base_pay=_FEBRUARY,
        topped_up_days_before=0,
    )
    march = _run(leave, ccnl_id="autorimesse-ic35", level_code="C4")
    april = _run(leave, ccnl_id="autorimesse-ic35", level_code="C4", month=4)
    assert _amounts(march)["absence_integration_item"] == ("intg", Decimal("1400.00"))
    assert "absence_integration_item" not in _amounts(april)
    assert _amounts(march)["maternity_item"] == ("inps", Decimal("868.00"))
    assert "insured_absence_ccnl_not_modelled" not in {i.code for i in march.issues}


@pytest.mark.census("autorimesse-ic35")
def test_autorimesse_prior_pieces_and_unknown_history() -> None:
    """With 25 used, five at 93.333333 * 50% add 233.33; unknown adds zero."""

    def leave(prior: int | None) -> ParentalLeaveEvent:
        return ParentalLeaveEvent(
            date(2026, 3, 1),
            date(2026, 3, 10),
            date(2022, 1, 1),
            _NOTHING,
            parental_base_pay=_FEBRUARY,
            topped_up_days_before=prior,
        )

    result = _run(leave(25), ccnl_id="autorimesse-ic35", level_code="C4")
    assert _amounts(result)["absence_integration_item"] == ("intg", Decimal("233.33"))
    unknown = _run(leave(None), ccnl_id="autorimesse-ic35", level_code="C4")
    assert "absence_integration_item" not in _amounts(unknown)
    assert "parental_top_up_history_unknown" in {i.code for i in unknown.issues}


def test_an_earlier_leave_and_the_earlier_month_of_this_one_both_count() -> None:
    """10 days of an earlier leave; March 21 days here: April gets the last 0.

    The counter holds only the earlier leaves (10); the run counts the 21
    March days of this leave itself: 10 + 21 > 30, so April adds nothing
    and March pays 20 days, 20 * 93.333333 * 50% = 933.33.
    """
    leave = ParentalLeaveEvent(
        date(2026, 3, 11),
        date(2026, 4, 9),
        date(2022, 1, 1),
        _NOTHING,
        parental_base_pay=_FEBRUARY,
        topped_up_days_before=10,
    )
    march = _run(leave, ccnl_id="autorimesse-ic35", level_code="C4")
    april = _run(leave, ccnl_id="autorimesse-ic35", level_code="C4", month=4)
    assert _amounts(march)["absence_integration_item"] == ("intg", Decimal("933.33"))
    assert "absence_integration_item" not in _amounts(april)


@pytest.mark.census("materiali-costruzione-lapidei-confapi")
def test_lapidei_starts_in_july_and_excludes_enhanced_months() -> None:
    """On July 1 the 30% becomes eligible; enhanced months never qualify."""

    def leave(year: int, month: int, born: date) -> ParentalLeaveEvent:
        return ParentalLeaveEvent(
            date(year, month, 1),
            date(year, month, 10),
            born,
            _NOTHING,
            parental_base_pay=_FEBRUARY,
            topped_up_days_before=0,
        )

    clause = load_ccnl("materiali-costruzione-lapidei-confapi").work_rules
    assert clause is not None
    assert clause.insured_absence is not None
    rule = clause.insured_absence.parental
    assert rule is not None
    june_day, july_day = date(2025, 6, 30), date(2025, 7, 1)
    days = ParentalDays(rates={june_day: Decimal("0.3"), july_day: Decimal("0.3")})
    assert _top_up_days(
        leave(2025, 6, date(2022, 1, 1)),
        days,
        (june_day, july_day),
        rule,
        Decimal("0.3"),
    ) == [july_day]

    def lapidei(event: ParentalLeaveEvent) -> PeriodResult:
        return _run(
            event,
            year=2026,
            month=7,
            ccnl_id="materiali-costruzione-lapidei-confapi",
            level_code="8",
        )

    enhanced_days = ParentalDays(rates={july_day: Decimal("0.8")})
    assert (
        _top_up_days(
            leave(2025, 7, date(2025, 1, 1)),
            enhanced_days,
            (july_day, july_day),
            rule,
            Decimal("0.3"),
        )
        == []
    )
    single = ParentalLeaveEvent(
        july_day,
        july_day,
        date(2022, 1, 1),
        _NOTHING,
        single_parent=True,
        topped_up_days_before=0,
    )
    assert _top_up_days(single, days, (july_day, july_day), rule, Decimal("0.3")) == []
    july = lapidei(leave(2026, 7, date(2022, 1, 1)))
    assert "insured_absence_without_daily_quota" not in {i.code for i in july.issues}
    # Daily quota 1/26 (maintainer decision of 2026-12-06): INPS 30% of the
    # daily base 2400 x 13/12 / 30 = 86.67 for 10 days, top-up 20% of it.
    amounts = _amounts(july)
    assert amounts["maternity_item"] == ("inps", Decimal("260.00"))
    assert amounts["absence_integration_item"] == ("intg", Decimal("173.33"))


@pytest.mark.census("materiali-costruzione-lapidei-confapi")
@pytest.mark.parametrize(
    ("born", "prior", "single", "inps", "top_up"),
    [
        # 30% of 2,400 x 13/12 / 30 = 86.67, 10 days; the other 70%.
        (date(2022, 1, 1), 0, False, "260.00", "606.67"),
        # The 90 days of the clause before are used up, six months are not.
        (date(2022, 1, 1), 90, False, "260.00", "606.67"),
        # 5 days are left of 180.
        (date(2022, 1, 1), 175, False, "260.00", "303.33"),
        (date(2022, 1, 1), 180, False, "260.00", None),
        # A month the law pays at 80% is topped up too.
        (date(2026, 6, 1), 0, False, "693.33", "173.33"),
        # Letter c) of art. 32 c. 1 is not in the clause.
        (date(2022, 1, 1), 0, True, "260.00", None),
    ],
    ids=["whole", "after-ninety", "cap", "used-up", "enhanced", "single"],
)
def test_lapidei_tops_up_to_the_whole_from_2027(
    born: date, prior: int, single: bool, inps: str, top_up: str | None
) -> None:
    """Art. 52 of the 2026 renewal: 100% for six months from 1 January 2027."""
    leave = ParentalLeaveEvent(
        date(2027, 1, 1),
        date(2027, 1, 10),
        born,
        _NOTHING,
        single_parent=single,
        parental_base_pay=_FEBRUARY,
        topped_up_days_before=prior,
    )
    amounts = _amounts(
        _run(
            leave,
            year=2027,
            month=1,
            ccnl_id="materiali-costruzione-lapidei-confapi",
            level_code="8",
        )
    )

    assert amounts["maternity_item"] == ("inps", Decimal(inps))
    found = amounts.get("absence_integration_item")
    assert found == (None if top_up is None else ("intg", Decimal(top_up)))


def test_the_leave_ends_before_the_child_is_fourteen() -> None:
    """Art. 32 c. 1: the leave is due in the first fourteen years."""
    leave = ParentalLeaveEvent(
        date(2026, 3, 1),
        date(2026, 3, 31),
        date(2012, 3, 15),
        _NOTHING,
        parental_base_pay=_FEBRUARY,
    )

    with pytest.raises(InvalidInputError, match="14th birthday"):
        _run(leave)


def _autorimesse(prior: int | None, *, born: date = date(2022, 1, 1)) -> PeriodResult:
    leave = ParentalLeaveEvent(
        date(2026, 3, 1),
        date(2026, 3, 10),
        born,
        _NOTHING,
        parental_base_pay=_FEBRUARY,
        topped_up_days_before=prior,
    )
    return _run(leave, ccnl_id="autorimesse-ic35", level_code="C4")


def _reason_of(result: PeriodResult) -> str:
    (decision,) = (d for d in result.decisions if d.capability == "parental_leave")
    return decision.reason_code


@pytest.mark.parametrize("prior", [30, 31], ids=["used-up", "beyond"])
def test_a_used_up_cap_tops_up_nothing(prior: int) -> None:
    """30 days already topped up by earlier leaves: none left."""
    result = _autorimesse(prior)
    assert "absence_integration_item" not in _amounts(result)
    assert _reason_of(result) == "ccnl_treatment_applied"


def test_the_counter_is_a_missing_fact_only_where_the_ccnl_tops_up() -> None:
    """Autorimesse without the counter: an incomplete issue naming the fact."""
    result = _autorimesse(None)
    (issue,) = (i for i in result.issues if i.code == "parental_top_up_history_unknown")
    assert (issue.status, issue.capability, issue.fact, issue.cause) == (
        "incomplete",
        "parental_leave",
        "topped_up_days_before",
        "fact",
    )
    assert issue.message.startswith(
        "ParentalLeaveEvent.topped_up_days_before is required to cap "
    )
    assert _reason_of(result) == "statutory_only"
    plain = _run(
        ParentalLeaveEvent(
            date(2026, 3, 2),
            date(2026, 3, 13),
            _BORN,
            _NOTHING,
            parental_base_pay=_FEBRUARY,
        )
    )
    assert "parental_top_up_history_unknown" not in {i.code for i in plain.issues}
    assert "absence_integration_item" not in _amounts(plain)


def test_an_enhanced_day_at_eighty_percent_needs_no_top_up() -> None:
    """A child born in 2025: INPS already pays 80%, the top-up adds nothing."""
    result = _autorimesse(0, born=_BORN)
    assert "absence_integration_item" not in _amounts(result)


def test_the_cohort_issue_explains_the_eighty_percent_months() -> None:
    """The message of the unstated end of the maternity leave."""
    leave = ParentalLeaveEvent(
        date(2026, 3, 2),
        date(2026, 3, 13),
        date(2022, 6, 1),
        _NOTHING,
        parental_base_pay=_FEBRUARY,
    )
    (issue,) = (
        i for i in _run(leave).issues if i.code == "parental_protection_end_unknown"
    )
    assert issue.message.startswith(
        "the months INPS pays at 80% depend on the day the last maternity "
    )


def _ced_may(patron_saint_day: str | None) -> PeriodResult:
    """Return May 2026 of a CED optional leave over the whole month.

    Returns:
        The result of the run.
    """
    leave = ParentalLeaveEvent(
        date(2026, 5, 1),
        date(2026, 5, 31),
        _BORN,
        _NOTHING,
        _MATERNITY_END,
        parental_base_pay=InpsSicknessBase(Decimal(1000), Decimal(0)),
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 5),
            payment_date=date(2026, 5, 27),
            employment=Employment(
                ccnl_id="ced-assoced",
                level_code="3",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), patron_saint_day=patron_saint_day
            ),
            facts=PeriodFacts(events=(leave,)),
        )
    )


def test_a_stated_patron_day_is_a_covered_holiday_of_the_optional_leave() -> None:
    """Monday 4 May as patron day adds a second 40.49 top-up to 1 May's."""
    plain = _amounts(_ced_may(None))["absence_integration_item"]
    patron = _amounts(_ced_may("05-04"))["absence_integration_item"]
    assert plain == ("intg", Decimal("40.49"))
    assert patron == ("intg", Decimal("80.98"))


def test_a_ccnl_without_insured_absence_rules_pays_the_statutory_leave() -> None:
    """Acconciatura has no CCNL rules of the leave: INPS only, no top-up."""
    result = _run(
        _march(),
        category=WorkerCategory.OPERAIO,
        ccnl_id="acconciatura-estetica-confartigianato",
        level_code="3",
    )
    amounts = _amounts(result)
    assert "maternity_item" in amounts
    assert "absence_integration_item" not in amounts


def test_a_ccnl_that_adds_nothing_is_not_a_gap() -> None:
    """FIPE art. 199 c. 12: the statutory indemnity is the whole treatment."""
    result = _run(
        ParentalLeaveEvent(
            date(2026, 3, 2),
            date(2026, 3, 13),
            _BORN,
            ParentalLeaveTaken(0, 0, 0),
            parental_base_pay=InpsSicknessBase(Decimal(2400), Decimal(0)),
        ),
        ccnl_id="pubblici-esercizi-fipe-angem",
        level_code="4",
    )

    assert _reason_of(result) == "ccnl_treatment_applied"
    assert "insured_absence_ccnl_not_modelled" not in {i.code for i in result.issues}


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
