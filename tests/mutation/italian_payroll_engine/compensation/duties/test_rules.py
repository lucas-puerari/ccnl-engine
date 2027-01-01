"""The difference for the duties of a higher level: stretches and refusals."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.duties.models import ReplacementRetention
from italian_payroll_engine.compensation.duties.rules import (
    _higher_minimum,
    _retention_candidate,
    clause_of,
    duties_rules,
    split_month,
    terms_day,
    with_duties,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError, UnknownLevelError
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    HigherDuties,
    IndividualElement,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.results import PeriodResult

_ID = "informatica-pmi-unimatica"
_CCNL = bundled_repository().load_ccnl(_ID)
_HIRED = date(2025, 1, 1)


def _request(*duties: HigherDuties, **facts: object) -> PeriodCalculationRequest:
    values = {
        "employer": EmployerProfile(headcount=Headcount(20)),
        "period_id": PeriodId(year=2026, month=3),
        "payment_date": date(2026, 3, 18),
        "ccnl_id": _ID,
        "level_code": "6",
        "category": WorkerCategory.IMPIEGATO,
        "opening_state": PeriodState.zero(),
        "employment_period": EmploymentPeriod(_HIRED),
        "roles": frozenset(),
        "seniority": SeniorityFact(0, date(2026, 3, 1), SenioritySource.PAYSLIP),
        "higher_duties": duties,
        **facts,
    }
    return PeriodCalculationRequest(**values)  # type: ignore[arg-type]


def _run(request: PeriodCalculationRequest) -> PeriodResult:
    return calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )


def _duties(result: PeriodResult) -> Decimal:
    found = (i.amount for i in result.pay_items if "HIGHER_DUTIES" in i.item_id)
    return sum(found, Decimal(0))


def _starts(request: PeriodCalculationRequest, kind: RunKind) -> list[tuple[int, str]]:
    split, _ = split_month(request, _CCNL, kind)
    return [(s.starts_on.day, s.level_code) for s in split.month_segments]


@pytest.mark.census("autoferrotranvieri-internavigatori")
@pytest.mark.parametrize(
    ("replacement", "expected"),
    [(False, "35.32"), (True, "0")],
    ids=["reggenza", "substitution"],
)
def test_reggenza_excludes_substitution(replacement: bool, expected: str) -> None:
    """Pay 1,367.15 - (1,288.97 + 42.86) = 35.32, or zero to a substitute."""
    request = _request(
        HigherDuties("110", date(2026, 3, 1), replaces_absent=replacement),
        ccnl_id="autoferrotranvieri-internavigatori",
        level_code="100",
        category=WorkerCategory.OPERAIO,
    )
    assert _duties(_run(request)) == Decimal(expected)


def test_the_stretches_of_the_month() -> None:
    """One from each day the duties change inside the employed days."""
    inside = _request(HigherDuties("5", date(2026, 3, 10), date(2026, 3, 20)))
    whole = _request(HigherDuties("5", date(2026, 3, 1), date(2026, 3, 31)))
    before = _request(HigherDuties("5", date(2026, 2, 2), date(2026, 2, 28)))
    last = _request(HigherDuties("5", date(2026, 3, 31)))

    assert _starts(inside, RunKind.REGULAR) == [(1, "6"), (10, "6"), (21, "6")]
    assert _starts(inside, RunKind.TERMINATION) == [(1, "6"), (10, "6"), (21, "6")]
    assert _starts(inside, RunKind.THIRTEENTH) == []
    assert _starts(last, RunKind.REGULAR) == [(1, "6"), (31, "6")]
    assert split_month(whole, _CCNL, RunKind.REGULAR) == (whole, None)
    assert split_month(before, _CCNL, RunKind.REGULAR) == (before, None)


def test_the_end_of_the_employment_is_the_last_day() -> None:
    """Duties that end with the employment split nothing after it."""
    end = date(2026, 3, 20)
    request = _request(
        HigherDuties("5", date(2026, 3, 1), end),
        employment_period=EmploymentPeriod(_HIRED, end),
    )

    assert terms_day(request, RunKind.REGULAR) == end
    assert _starts(request, RunKind.REGULAR) == []


def test_the_day_an_extra_month_reads() -> None:
    """The day of the payment, no later than the end of its month."""
    late = _request(payment_date=date(2026, 4, 2))

    assert terms_day(_request(), RunKind.THIRTEENTH) == date(2026, 3, 18)
    assert terms_day(late, RunKind.THIRTEENTH) == date(2026, 3, 31)
    assert terms_day(_request(), RunKind.REGULAR) == date(2026, 3, 31)


def test_a_promotion_the_seniority_states() -> None:
    """The month is split at the promotion and at the ends of the duties.

    Level 5 from the 18th; the duties of level 4 all month: (2185.72 -
    1941.05) x 12 / 22 + (2185.72 - 2065.18) x 10 / 22 = 133.46 + 54.79.
    """
    promoted = SeniorityFact(
        0,
        date(2026, 3, 1),
        SenioritySource.PAYSLIP,
        promotion=SeniorityPromotion(date(2026, 3, 18), "6"),
    )
    request = _request(
        HigherDuties("4", date(2026, 3, 1)), level_code="5", seniority=promoted
    )

    assert _starts(request, RunKind.REGULAR) == [(1, "6"), (18, "5")]
    assert _duties(_run(request)) == Decimal("188.25")


def test_the_rule_the_run_read() -> None:
    """The clause is among the rules only when the duties touch the month."""
    march = _request(HigherDuties("5", date(2026, 3, 31)))
    february = _request(HigherDuties("5", date(2026, 2, 1), date(2026, 2, 28)))
    ((path, provenance),) = duties_rules(march, _CCNL)
    clause = clause_of(_CCNL)

    assert clause is not None
    assert path.endswith(":work_rules.higher_duties")
    assert provenance is clause.provenance
    assert duties_rules(february, _CCNL) == ()
    assert clause_of(_CCNL.model_copy(update={"work_rules": None})) is None


def test_an_unknown_level_and_an_apprentice() -> None:
    """Neither can be paid the difference."""
    with pytest.raises(UnknownLevelError) as unknown:
        _run(_request(HigherDuties("ZZ", date(2026, 3, 1))))
    assert (unknown.value.level_code, unknown.value.ccnl_id) == ("ZZ", _ID)
    with pytest.raises(InvalidInputError, match="an apprentice") as raised:
        _run(
            _request(
                HigherDuties("5", date(2026, 3, 1)),
                contract_type=Apprentice(
                    months_elapsed=5, track="professionalizzante_36"
                ),
            )
        )
    assert raised.value.field == "Employment.higher_duties"
    assert raised.value.feature == "base_salary"


@pytest.mark.parametrize(
    ("role", "gap"), [("oil_industry", "0"), ("sugar_industry", "3.09")]
)
def test_cash_above_the_higher_minimum_leaves_only_the_section_premium(
    role: str, gap: str
) -> None:
    """Excess actual pay cannot absorb a separate fixed production premium."""
    request = _request(
        HigherDuties("5", date(2026, 3, 1), replaces_absent=False),
        ccnl_id="alimentari-federalimentare",
        roles=frozenset({role}),
        individual_elements=(IndividualElement("duty_cash", Decimal(1000)),),
    )
    assert _duties(_run(request)) == Decimal(gap)


def test_the_ratei_of_an_end_during_the_duties() -> None:
    """The ratei liquidated are on the pay in force on the last day."""
    end = date(2026, 3, 20)
    period = EmploymentPeriod(_HIRED, end)

    def ratei(*duties: HigherDuties) -> Decimal:
        result = _run(_request(*duties, employment_period=period))
        return sum(
            (i.amount for i in result.pay_items if "thirteenth" in i.item_id),
            Decimal(0),
        )

    running = ratei(HigherDuties("5", date(2026, 3, 10), end))
    # Three twelfths of 124.13.
    assert running - ratei() == Decimal("31.03")
    assert ratei(HigherDuties("5", date(2026, 3, 2), date(2026, 3, 13))) == ratei()


@pytest.fixture
def retention_agreement() -> CCNL:
    """Build controlled minima and a replacement retention rule.

    Returns:
        The agreement with a six-month wait and minima of 1800 and 2000.
    """
    work = _CCNL.work_rules
    assert work is not None
    assert work.higher_duties is not None
    rule = ReplacementRetention(
        after_months=6,
        fraction=Decimal("0.5"),
        provenance=work.higher_duties.provenance,
    )
    levels = tuple(
        _CCNL.level_by_code(code).model_copy(
            update={
                "base_salary": TimeSeries(
                    periods=(
                        ValidityPeriod(
                            valid_from=date(2025, 1, 1),
                            valid_until=None,
                            value=Decimal(amount),
                        ),
                    )
                )
            }
        )
        for code, amount in (("6", 1800), ("5", 2000))
    )
    return _CCNL.model_copy(
        update={
            "levels": levels,
            "work_rules": work.model_copy(update={"replacement_retention": rule}),
        }
    )


def test_a_completed_replacement_retains_half_the_gap(
    retention_agreement: CCNL,
) -> None:
    """Six months ended in February: (2000 - 1800) / 2 / 2 = 50 at half time."""
    ccnl = retention_agreement
    replacement = HigherDuties("5", date(2025, 9, 1), date(2026, 2, 28), True)
    request = _request(
        replacement,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    paid = MonthlyPayChain(Decimal(900), Decimal(0), ())
    march = date(2026, 3, 1)
    retained = with_duties(paid, request, ccnl, march)
    ((line, amount),) = retained.allowances
    assert (line.code, amount) == ("REPLACEMENT_RETENTION", Decimal(50))
    assert with_duties(
        paid, request, ccnl, march, part_time=False
    ).allowances_total == Decimal(100)
    work = ccnl.work_rules
    assert work is not None
    assert work.replacement_retention is not None
    assert line.provenance is work.replacement_retention.provenance
    ((path, source),) = duties_rules(request, ccnl)
    assert path.endswith(":work_rules.replacement_retention")
    assert source is line.provenance
    without_work = ccnl.model_copy(update={"work_rules": None})
    assert with_duties(paid, request, without_work, march) is paid
    assert _retention_candidate(request, without_work, march) is None
    assert _retention_candidate(request, ccnl, replacement.ended_on or march) is None


def test_section_rules_and_last_day_of_the_replacement_wait() -> None:
    """Only 20 March is payable after a nineteen-day wait ending that day."""
    ccnl = bundled_repository().load_ccnl("alimentari-federalimentare")
    work, ruleset = ccnl.work_rules, ccnl.ruleset
    assert work is not None
    assert ruleset is not None
    role = "sugar_industry"
    special = work.higher_duties_by_role[role].model_copy(
        update={"replacement_wait_days": 19}
    )
    ccnl = ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={"higher_duties_by_role": {role: special}}
            ),
            "ruleset": ruleset.model_copy(update={"id": "ccnl/section-test"}),
        }
    )
    duty = HigherDuties("5", date(2026, 3, 1), date(2026, 3, 20), True)
    hours = WeeklyHours(Decimal(20))
    request = _request(duty, roles=frozenset({role}), weekly_hours=hours)
    split, _ = split_month(request, ccnl, RunKind.REGULAR)
    assert [(s.starts_on.day, s.weekly_hours) for s in split.month_segments] == [
        (1, hours),
        (20, hours),
        (21, hours),
    ]
    assert duties_rules(request, ccnl) == (
        (
            "ccnl/section-test:work_rules.higher_duties_by_role.sugar_industry",
            special.provenance,
        ),
    )


def test_duties_ending_on_first_day_touch_an_undated_employment() -> None:
    """The assignment covers 1 March only; day 2 restores ordinary duties."""
    duty = HigherDuties("5", date(2026, 2, 15), date(2026, 3, 1), False)
    request = _request(duty, employment_period=None)
    assert _starts(request, RunKind.REGULAR) == [(1, "6"), (2, "6")]
    assert duties_rules(request, _CCNL)


def test_minimum_uses_the_first_day_and_rejects_an_equal_salary() -> None:
    """The first day has a tied 1941.05 minimum; the next day is 2065.18."""
    level = _CCNL.level_by_code("5")
    salary = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 3, 1),
                valid_until=date(2026, 3, 2),
                value=Decimal("1941.05"),
            ),
            ValidityPeriod(
                valid_from=date(2026, 3, 2), valid_until=None, value=Decimal("2065.18")
            ),
        )
    )
    higher = level.model_copy(update={"base_salary": salary})
    ccnl = _CCNL.model_copy(update={"levels": (_CCNL.level_by_code("6"), higher)})
    duty = HigherDuties("5", date(2026, 3, 1))
    with pytest.raises(InvalidInputError) as caught:
        _higher_minimum(duty, _request(duty), ccnl, frozenset())
    assert caught.value.field == "Employment.higher_duties"


def test_higher_minimum_is_scaled_and_keeps_provenance_by_default() -> None:
    """2065.18 / 2 - 970.53 = 62.06 on duties at half time."""
    day = date(2026, 3, 1)
    duty = HigherDuties("5", day)
    request = _request(
        duty,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    clause = clause_of(_CCNL)
    assert clause is not None
    ((line, amount),) = with_duties(
        MonthlyPayChain(Decimal("970.53"), Decimal(0), ()), request, _CCNL, day
    ).allowances
    assert (line.code, amount, line.provenance) == (
        "HIGHER_DUTIES",
        Decimal("62.06"),
        clause.provenance,
    )


@pytest.mark.parametrize(
    ("hours", "gap"),
    [(None, "85.78"), (WeeklyHours(Decimal(20)), "42.89")],
    ids=["full_time", "half_time"],
)
def test_the_difference_between_the_two_minimums(
    hours: WeeklyHours | None, gap: str
) -> None:
    """Tessile SMI, March 2026: 1938.95 - 1853.17, whatever the worker earns.

    At half time the two minimums are 969.48 and 926.59.
    """
    day = date(2026, 3, 1)
    request = _request(
        HigherDuties("4", day),
        ccnl_id="tessile-smi",
        level_code="3",
        weekly_hours=hours,
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    above = MonthlyPayChain(Decimal(2500), Decimal(0), ())
    ccnl = bundled_repository().load_ccnl("tessile-smi")

    ((_, amount),) = with_duties(above, request, ccnl, day).allowances

    assert amount == Decimal(gap)


def _raised_on_the_16th(before: int, after: int) -> TimeSeries:
    start, raised = date(2026, 1, 1), date(2026, 3, 16)
    return TimeSeries(
        periods=(
            ValidityPeriod(valid_from=start, valid_until=raised, value=Decimal(before)),
            ValidityPeriod(valid_from=raised, valid_until=None, value=Decimal(after)),
        )
    )


@pytest.mark.parametrize("day", [1, 31])
def test_a_raise_inside_the_month_keeps_the_gap_of_the_two_minimums(day: int) -> None:
    """Level 3 at 1800 then 1900, level 4 at 1900 then 2000: always 100.

    No bundled table of this CCNL is raised inside a month, so the two
    minimums are written here.
    """
    ccnl = bundled_repository().load_ccnl("tessile-smi")
    raised = {
        "3": _raised_on_the_16th(1800, 1900),
        "4": _raised_on_the_16th(1900, 2000),
    }
    levels = tuple(
        level.model_copy(update={"base_salary": raised[level.code]})
        if level.code in raised
        else level
        for level in ccnl.levels
    )
    request = _request(
        HigherDuties("4", date(2026, 3, 1)), ccnl_id="tessile-smi", level_code="3"
    )

    ((_, amount),) = with_duties(
        MonthlyPayChain(Decimal(1800), Decimal(0), ()),
        request,
        ccnl.model_copy(update={"levels": levels}),
        date(2026, 3, day),
    ).allowances

    assert amount == Decimal(100)


def test_a_ccnl_without_the_clause_says_how_to_state_the_days() -> None:
    """The level itself is changed for the days at the higher one."""
    day = date(2026, 3, 1)
    paid = MonthlyPayChain(Decimal(900), Decimal(0), ())
    ccnl = _CCNL.model_copy(update={"work_rules": None})

    with pytest.raises(InvalidInputError) as error:
        with_duties(paid, _request(HigherDuties("5", day)), ccnl, day)

    assert str(error.value) == (
        "Employment.higher_duties: the data of this CCNL hold no clause that "
        "pays the difference from the minimum of the higher level; state the "
        "days at the higher level as EmploymentChange.level_code "
        "(CompetenceYearPlan.employment_changes), back to the level of the "
        "contract on the day after the last"
    )


def test_a_replacement_at_a_level_the_ccnl_lacks_is_refused(
    retention_agreement: CCNL,
) -> None:
    """The level retained from cannot be priced."""
    replacement = HigherDuties("9", date(2025, 9, 1), date(2026, 2, 28), True)
    paid = MonthlyPayChain(Decimal(900), Decimal(0), ())

    with pytest.raises(
        InvalidInputError, match=r"higher_duties: unknown replacement level 9$"
    ):
        with_duties(paid, _request(replacement), retention_agreement, date(2026, 3, 1))


def test_a_worker_since_promoted_to_the_replaced_level_retains_nothing(
    retention_agreement: CCNL,
) -> None:
    """The level replaced is now the worker's own: 2,000 - 2,000 = 0."""
    replacement = HigherDuties("5", date(2025, 9, 1), date(2026, 2, 28), True)
    request = _request(replacement, level_code="5")
    paid = MonthlyPayChain(Decimal(2000), Decimal(0), ())

    assert with_duties(paid, request, retention_agreement, date(2026, 3, 1)) is paid
