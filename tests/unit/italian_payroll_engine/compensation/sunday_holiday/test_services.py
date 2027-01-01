"""The further daily quota of a holiday falling on a Sunday.

L. 260/1949 art. 5 pays it for 25 April, 1 May and 2 June; a CCNL clause
(Chimica art. 11) names the other holidays it pays.  25 April 2027, 4 October
2026 and 1 November 2026 fall on a Sunday.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.change.stretch.models import MonthChains
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.compensation.sunday_holiday.rules import divisor as _divisor
from italian_payroll_engine.compensation.sunday_holiday.services import (
    _QUOTA_NOTICE,
    SundayHoliday,
    _paid,
    sunday_holiday,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId


@pytest.mark.parametrize(
    ("taxed", "bases"),
    [
        ((True, True, True), (3, 3, 3)),
        ((True, False, True), (3, 0, 3)),
        ((False, True, False), (0, 3, 0)),
    ],
)
def test_the_quota_adds_to_the_bases_it_is_taxed_in(
    taxed: tuple[bool, bool, bool], bases: tuple[int, int, int]
) -> None:
    """The quota enters the INPS, TFR and IRPEF bases its treatment names."""
    totals = _EventTotals(
        inps_base=Decimal(10),
        tfr_base=Decimal(20),
        irpef_base=Decimal(30),
        fringe_value=Decimal(0),
        fringe_inps=Decimal(0),
        fringe_irpef=Decimal(0),
        substitute_base=Decimal(0),
        limitations=frozenset({"other"}),
    )
    added = SundayHoliday(
        amount=Decimal(3), taxed=taxed, issues=(_QUOTA_NOTICE,)
    ).added_to(totals)

    assert [added.inps_base, added.tfr_base, added.irpef_base] == [
        Decimal(10 + bases[0]),
        Decimal(20 + bases[1]),
        Decimal(30 + bases[2]),
    ]
    assert added.issues == (_QUOTA_NOTICE,)
    assert added.limitations == {"other"}


@pytest.mark.parametrize(("in_base", "tfr"), [(True, "26.75"), (False, "20")])
def test_the_part_out_of_the_tfr_of_two_quotas(*, in_base: bool, tfr: str) -> None:
    """3 + 4 less 0.10 and 0.15, in the TFR base alone, when the item is in it."""
    totals = _EventTotals(
        inps_base=Decimal(10),
        tfr_base=Decimal(20),
        irpef_base=Decimal(30),
        fringe_value=Decimal(0),
        fringe_inps=Decimal(0),
        fringe_irpef=Decimal(0),
        substitute_base=Decimal(0),
    )
    taxed = (True, in_base, True)
    one = SundayHoliday(amount=Decimal(3), taxed=taxed, outside_tfr=Decimal("0.10"))
    two = SundayHoliday(amount=Decimal(4), taxed=taxed, outside_tfr=Decimal("0.15"))
    added = one.plus(two).added_to(totals)

    assert (added.inps_base, added.irpef_base) == (Decimal(17), Decimal(37))
    assert added.tfr_base == Decimal(tfr)


@pytest.mark.parametrize(
    ("method", "divisor"),
    [
        (DailyDivisorMethod.BY_22, Decimal(22)),
        (DailyDivisorMethod.BY_25, Decimal(25)),
        (DailyDivisorMethod.BY_26, Decimal(26)),
        (DailyDivisorMethod.BY_30, Decimal(30)),
        (DailyDivisorMethod.BY_HOURLY, None),
    ],
)
def test_the_divisor_follows_the_absence_method(
    method: DailyDivisorMethod, divisor: Decimal | None
) -> None:
    """Without a clause divisor, the CCNL absence divisor applies."""
    rules = load_ccnl("anas").work_rules
    assert rules is not None
    assert rules.absence_rules is not None
    absence = rules.absence_rules.model_copy(update={"daily_divisor_method": method})

    changed = rules.model_copy(update={"absence_rules": absence})
    assert _divisor(changed, None) == divisor


def test_the_divisor_defaults_to_26() -> None:
    """Without work rules or absence rules, the industria divisor of 26."""
    rules = load_ccnl("anas").work_rules
    assert rules is not None

    assert _divisor(None, None) == 26
    assert _divisor(rules.model_copy(update={"absence_rules": None}), None) == 26


def test_the_clause_divisor_prevails() -> None:
    """Chimica art. 16 point 2 divides by 25 despite its hourly absences."""
    rules = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert rules is not None
    assert rules.absence_rules is not None
    assert rules.absence_rules.daily_divisor_method is DailyDivisorMethod.BY_HOURLY

    assert _divisor(rules, rules.sunday_holidays) == 25
    clause = rules.sunday_holidays
    assert clause is not None
    without = rules.model_copy(
        update={"sunday_holidays": clause.model_copy(update={"divisor": None})}
    )
    assert _divisor(without, without.sunday_holidays) is None


@pytest.mark.parametrize(
    ("start", "end", "owed"),
    [
        (3, None, True),
        (4, None, True),
        (5, None, False),
        (1, 3, False),
        (1, 4, True),
        (1, 5, True),
    ],
)
def test_funivie_requires_service_on_november_fourth(
    start: int, end: int | None, *, owed: bool
) -> None:
    """The November quota is 1/26 of 1,504.59 + 517.73 if employed on day 4."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 11),
        payment_date=date(2026, 11, 27),
        ccnl_id="funivie-anef",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(
            date(2026, 11, start), None if end is None else date(2026, 11, end)
        ),
    )

    found = sunday_holiday(
        build_context(request, bundled_repository(), bundled_policies())
    )

    quota = (Decimal("2022.32") / 26).quantize(Decimal("0.01"))
    assert [
        i.amount for i in found.items if i.item_id.startswith("ex_november_fourth_")
    ] == ([quota] if owed else [])
    assert found.issues == ()


@pytest.mark.parametrize(
    ("start", "part_year"),
    [(date(2026, 7, 1), True), (date(2026, 1, 1), False), (date(2026, 1, 2), True)],
)
def test_a_part_year_without_a_service_clause_keeps_the_full_november_quota(
    start: date, *, part_year: bool
) -> None:
    """Ceramica pays 8/173 of 1,919.29 + 160.46 in August and flags uncertainty."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 8),
        payment_date=date(2026, 8, 27),
        ccnl_id="ceramica-industria-confindustria",
        level_code="D1",
        employment_period=EmploymentPeriod(start),
    )

    found = sunday_holiday(
        build_context(request, bundled_repository(), bundled_policies())
    )

    (item,) = (i for i in found.items if i.item_id.startswith("ex_november_fourth_"))
    assert item.amount == (Decimal("2079.75") * 8 / 173).quantize(Decimal("0.01"))
    (decision,) = found.decisions
    assert decision.inputs == {
        "monthly": Decimal("2079.75"),
        "hours": Decimal(8),
        "hourly_divisor": Decimal(173),
    }
    if not part_year:
        assert found.issues == ()
        return
    (issue,) = found.issues
    assert (issue.code, issue.blocks) == ("ex_november_fourth_full_quota", False)
    assert "Check whether the quota should be prorated" in issue.message


def test_bcc_pays_the_daily_quota_from_annual_pay() -> None:
    """Art. 114: one day at 90.66% of 13/12 of level 3AP1 pay over 21.5."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2027, 4),
        payment_date=date(2027, 4, 27),
        ccnl_id="bcc-credito-cooperativo",
        level_code="3AP1",
    )

    found = sunday_holiday(
        build_context(request, bundled_repository(), bundled_policies())
    )

    (item,) = found.items
    (decision,) = found.decisions
    assert item.amount == (
        Decimal("2742.34") * 13 / 12 * Decimal("0.9066") / Decimal("21.5")
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    assert decision.inputs["days"] == "2027-04-25"
    assert decision.inputs["yearly_payments"] == 13
    assert decision.inputs["annual_share"] == Decimal("0.9066")
    assert "half_days" not in decision.inputs
    assert found.issues == ()


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, None])
def test_the_category_selects_an_hourly_quota_or_an_unresolved_notice(
    category: WorkerCategory | None,
) -> None:
    """Metalmeccanico artigiano: each November holiday pays 40/6 hours to operai."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10)),
        period_id=PeriodId(2026, 11),
        payment_date=date(2026, 11, 27),
        ccnl_id="metalmeccanico-artigianato",
        level_code="4",
        category=category,
    )

    found = sunday_holiday(
        build_context(request, bundled_repository(), bundled_policies())
    )

    (decision,) = found.decisions
    assert decision.inputs["days"] == "2026-11-01,2026-11-01"
    if category is None:
        assert found.items == ()
        assert (decision.reason_code, decision.amount) == ("not_paid", Decimal(0))
        (issue,) = found.issues
        assert (issue.code, issue.blocks) == ("sunday_holiday_quota_unresolved", False)
    else:
        (item,) = found.items
        assert item.quantity == 2
        assert item.amount == (Decimal("1676.98") * 2 * 40 / 6 / 173).quantize(
            Decimal("0.01")
        )
        assert decision.reason_code == "ccnl_clause"
        assert found.issues == ()


def test_a_statutory_sunday_without_a_daily_divisor_is_unresolved() -> None:
    """L. 260/1949 art. 5: 25 April alone still needs a divisor to be paid."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10)),
        period_id=PeriodId(2027, 4),
        payment_date=date(2027, 4, 27),
        ccnl_id="metalmeccanico-artigianato",
        level_code="4",
    )

    found = sunday_holiday(
        build_context(request, bundled_repository(), bundled_policies())
    )

    assert found.items == ()
    (decision,) = found.decisions
    assert (decision.reason_code, decision.inputs, decision.amount) == (
        "not_paid",
        {"days": "2027-04-25"},
        Decimal(0),
    )
    assert [issue.code for issue in found.issues] == ["sunday_holiday_quota_unresolved"]


def test_november_quota_keeps_the_individual_share_outside_tfr() -> None:
    """Ceramica uses 8/173 of monthly pay, including EUR 173 excluded from TFR."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 8),
        payment_date=date(2026, 8, 27),
        ccnl_id="ceramica-industria-confindustria",
        level_code="D1",
        individual_elements=(
            IndividualElement("supplement", Decimal(173), tfr_relevant=False),
        ),
    )

    found = sunday_holiday(
        build_context(request, bundled_repository(), bundled_policies())
    )

    assert found.outside_tfr == Decimal(8)


def test_shift_average_is_added_to_the_pay_in_force_for_each_quota() -> None:
    """At /25, April 25 pays 3100/25 and April 11 pays half of 2100/25."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2027, 4),
        payment_date=date(2027, 4, 27),
        ccnl_id="chimica-affini-pmi-unionchimica",
        level_code="D",
        shift_premium_average=Decimal(100),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    early = MonthlyPayChain(Decimal(2000), Decimal(0), ())
    late = MonthlyPayChain(Decimal(3000), Decimal(0), ())
    month = MonthlyPayChain(Decimal(2500), Decimal(0), ())
    chains = MonthChains(
        month=month,
        full_time=month,
        stretches=((date(2027, 4, 1), early), (date(2027, 4, 16), late)),
        full_stretches=(early, late),
    )

    found = _paid(
        replace(ctx, regular_chain=month, month_chains=chains),
        None,
        [date(2027, 4, 25)],
        Decimal(25),
        [date(2027, 4, 11)],
    )

    assert found.amount == Decimal(166)
    (decision,) = found.decisions
    assert decision.inputs["monthly"] == Decimal(2600)
    # Art. 27 excludes the premium from TFR: 166 x 100 / 2600, to cents.
    assert found.outside_tfr == Decimal("6.38")


@pytest.mark.parametrize(
    ("half_day", "units"), [(None, Decimal(2)), ("08-23", Decimal("2.5"))]
)
def test_marittimi_pays_contract_days_and_half_days_without_ear(
    half_day: str | None, units: Decimal
) -> None:
    """Art. 12: 16 August is a full day; an added semifestive Sunday pays half."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 8),
        payment_date=date(2026, 8, 27),
        ccnl_id="marittimi-industria-armatoriale",
        level_code="III",
        full_time_week_days=5,
    )
    # Annex 1: the level III minimum is 1755; Annex 1 bis EAR is excluded.
    amount = (1755 * units / 26).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    ctx = build_context(request, bundled_repository(), bundled_policies())
    if half_day is not None:
        ccnl = ctx.contract.ccnl
        rules = ccnl.work_rules
        assert rules is not None
        clause = rules.sunday_holidays
        assert clause is not None
        clause = clause.model_copy(update={"half_days": (*clause.half_days, half_day)})
        rules = rules.model_copy(update={"sunday_holidays": clause})
        ctx = replace(
            ctx,
            contract=replace(
                ctx.contract, ccnl=ccnl.model_copy(update={"work_rules": rules})
            ),
        )

    found = sunday_holiday(ctx)

    (item,) = found.items
    (decision,) = found.decisions
    assert (item.quantity, item.amount) == (units, amount)
    assert decision.inputs["days"] == "2026-08-15,2026-08-16"
    assert decision.inputs.get("half_days") == (
        None if half_day is None else "2026-08-23"
    )


def test_a_suspended_holiday_does_not_pay_a_quota() -> None:
    """Turismo art. 127 c. 6 leaves All Saints unpaid during suspension."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 11),
        payment_date=date(2026, 11, 27),
        ccnl_id="turismo-federalberghi",
        level_code="4",
        events=(
            AbsenceEvent(
                date(2026, 11, 1), Decimal(8), reason="disciplinary_suspension"
            ),
        ),
    )

    assert (
        sunday_holiday(build_context(request, bundled_repository(), bundled_policies()))
        == SundayHoliday()
    )


def test_sunday_uses_the_sunday_list_not_the_rest_day_list() -> None:
    """Unionchimica art. 19 includes All Saints in the minimum on Sundays."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 11),
        payment_date=date(2026, 11, 27),
        ccnl_id="chimica-affini-pmi-unionchimica",
        level_code="D",
    )

    assert (
        sunday_holiday(build_context(request, bundled_repository(), bundled_policies()))
        == SundayHoliday()
    )


@pytest.mark.parametrize(
    ("permits", "paid_days", "permit_record"),
    [
        ((), "2026-06-04,2026-06-29", None),
        (("06-29",), "2026-06-04", "06-29:2026-06-29"),
        (
            ("06-29", "corpus_domini"),
            "",
            "06-29:2026-06-29,corpus_domini:2026-06-04",
        ),
    ],
)
def test_a_former_holiday_pays_an_extra_day_unless_swapped_for_rest(
    permits: tuple[str, ...], paid_days: str, permit_record: str | None
) -> None:
    """Portieri art. 79: 2600/26 for each former holiday not taken as rest."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 6),
        payment_date=date(2026, 6, 27),
        ccnl_id="portieri-fabbricati-confedilizia",
        level_code="A3",
        holidays_as_permit=permits,
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    chain = MonthlyPayChain(Decimal(2600), Decimal(0), ())

    found = sunday_holiday(replace(ctx, regular_chain=chain))

    assert found.issues == ()
    if paid_days:
        (item,) = found.items
        assert item.item_id.startswith("further_holiday_")
        assert item.amount == Decimal(100 * (2 - len(permits)))
        (paid,) = (d for d in found.decisions if d.reason_code == "ccnl_clause")
        assert paid.inputs["days"] == paid_days
    else:
        assert found.items == ()
    if permit_record is not None:
        (swapped,) = (d for d in found.decisions if d.reason_code == "taken_as_permit")
        assert (swapped.amount, swapped.inputs) == (Decimal(0), {"days": permit_record})
