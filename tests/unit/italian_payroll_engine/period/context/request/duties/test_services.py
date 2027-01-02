"""Hours of a month worked on the duties of a higher level, March 2026.

Case di cura private (AIOP-ARIS) pays a monthly wage over 156 hours: level C
1,803.61, C1 1,857.14, D 1,953.87, D2 2,084.77, DS 2,101.08; the indemnity of
a healthcare coordinator of D2 is 129.11.  Edilizia ANCE pays operai by the
hour over 173, the custodi D2 over 208.  Portieri (Confedilizia) print the
hour of the base salary cut to three places: B1, 1,519.10 over 173.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.proration.month.results import CountedHours
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError, UnknownLevelError
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    LevelHours,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.period.context.request.chain.services import base_chain
from italian_payroll_engine.period.context.request.duties import services
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.models import SeniorityIncrements

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.proration.results import RunProration
    from italian_payroll_engine.period.context.services import RunContext

_REPO = bundled_repository()


def _context(
    ccnl_id: str,
    level: str,
    *,
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
    weekly: int | None = None,
    full_week: int = 36,
    roles: frozenset[str] = frozenset(),
) -> RunContext:
    """Return the March run of a worker of ``level``, no hours stated.

    Returns:
        The run context.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id=ccnl_id,
        level_code=level,
        category=category,
        opening_state=PeriodState.zero(),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        roles=roles,
        weekly_hours=None if weekly is None else WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=(
            None if weekly is None else WeeklyHours(Decimal(full_week))
        ),
    )
    return build_context(request, _REPO, bundled_policies())


def _clinic(
    level: str = "C",
    *,
    weekly: int | None = None,
    roles: frozenset[str] = frozenset(),
) -> RunContext:
    return _context("sanita-privata-aiop-aris", level, weekly=weekly, roles=roles)


def _with_ruleset_id(ctx: RunContext, ruleset_id: str | None) -> RunContext:
    """Use a published identity distinct from the slug, or omit the identity.

    Returns:
        The run context with the selected identity.
    """
    ccnl = ctx.contract.ccnl
    assert ccnl.ruleset is not None
    if ccnl.ruleset.id == ruleset_id:
        return ctx
    identity = (
        None
        if ruleset_id is None
        else ccnl.ruleset.model_copy(update={"id": ruleset_id})
    )
    return replace(
        ctx,
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"ruleset": identity})
        ),
    )


def _with_increments(ctx: RunContext, increments: SeniorityIncrements) -> RunContext:
    """Use a test seniority schedule for a worker hired in January 2023.

    Returns:
        The run context with the hire date and schedule set.
    """
    hired = date(2023, 1, 1)
    request = replace(
        ctx.request,
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    )
    ccnl = ctx.contract.ccnl
    parameters = ccnl.parameters.model_copy(update={"seniority_increments": increments})
    updated = type(ccnl).model_validate({**dict(ccnl), "parameters": parameters})
    return replace(ctx, request=request, contract=replace(ctx.contract, ccnl=updated))


def _with_impiegato_gap(ctx: RunContext) -> RunContext:
    """Leave the impiegato increment of the worker's level unextracted.

    Returns:
        The run context with a gap only in the other category's schedule.
    """
    ccnl = ctx.contract.ccnl
    level = ctx.contract.level
    gap = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=level.base_salary.periods[0].valid_from,
                valid_until=None,
                gap_kind=SalaryGapKind.MISSING,
            ),
        ),
    )
    return _with_increments(
        ctx,
        SeniorityIncrements(
            cadence_months=24,
            maximum_count=1,
            amount_by_level={},
            amount_by_level_by_category={WorkerCategory.IMPIEGATO: {level.code: gap}},
            provenance=ccnl.parameters.seniority_increments.provenance,
        ),
    )


def _priced(ctx: RunContext, *at_levels: tuple[str, int]) -> RunProration:
    """Return the proration of ``ctx`` with 156 hours, some at other levels.

    Returns:
        The proration.
    """
    hours = ContributableHours(
        Decimal(156),
        at_levels=tuple(LevelHours(code, Decimal(n)) for code, n in at_levels),
    )
    return services.with_level_hours(
        ctx.proration,
        replace(ctx.request, ordinary_hours_worked=hours),
        ctx.contract,
        ctx.worker_category,
        _REPO,
    )


def _premium(proration: RunProration) -> Decimal:
    assert proration.duty_pay is not None
    return proration.duty_pay[1]


def test_each_higher_level_adds_its_difference() -> None:
    """39 h at D and 39 at C1: (150.26 + 53.53) x 39 / 156 = 50.95."""
    priced = _priced(_clinic(), ("D", 39), ("C1", 39))
    assert _premium(priced) == Decimal("50.95")


@pytest.mark.parametrize(
    ("ruleset_id", "rule_name"),
    [
        (
            "ccnl/sanita-privata-aiop-aris",
            "ccnl/sanita-privata-aiop-aris:monthly_duty_hours",
        ),
        (None, "ccnl/sanita-privata-aiop-aris:monthly_duty_hours"),
        ("ccnl/clinic-agreement", "ccnl/clinic-agreement:monthly_duty_hours"),
    ],
)
def test_the_premium_is_a_line_of_its_own_sourced_by_the_clause(
    ruleset_id: str | None, rule_name: str
) -> None:
    """The element and its source use the published identity before the slug."""
    ctx = _with_ruleset_id(_clinic(), ruleset_id)
    priced = _priced(ctx, ("D", 78))
    assert priced.duty_pay is not None
    line, amount = priced.duty_pay
    clause = ctx.contract.ccnl.parameters.monthly_duty_hours
    assert (line.code, line.description) == (
        "HIGHER_DUTY_HOURS",
        "difference for exceptional hours at higher levels",
    )
    assert line.provenance == clause
    assert line.monthly.value_at(date(2026, 3, 27)) == amount == Decimal("75.13")
    assert priced.rules[-1] == (rule_name, clause)


def test_a_part_time_worker_is_paid_the_difference_at_full_time() -> None:
    """On half a week the difference of the monthly wages is still 150.26."""
    priced = _priced(_clinic(weekly=18), ("D", 78))
    assert _premium(priced) == Decimal("75.13")


@pytest.mark.parametrize(
    ("higher_counted_from", "expected"),
    [
        # One increment at each level: (150.26 + 20 - 10) / 2.
        (None, Decimal("80.13")),
        # Only the own level has matured an increment: (150.26 - 10) / 2.
        (date(2025, 1, 1), Decimal("70.13")),
    ],
    ids=["both-levels", "own-level-only"],
)
def test_the_monthly_difference_includes_the_workers_seniority_at_each_level(
    higher_counted_from: date | None, expected: Decimal
) -> None:
    """A test schedule gives impiegati a biennial increment of 10 at C and 20 at D."""
    clinic = _clinic()
    ccnl = clinic.contract.ccnl
    amounts = {
        code: TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=ccnl
                    .level_by_code(code)
                    .base_salary.periods[0]
                    .valid_from,
                    valid_until=None,
                    value=Decimal(amount),
                ),
            )
        )
        for code, amount in (("C", 10), ("D", 20))
    }
    increments = SeniorityIncrements(
        cadence_months=24,
        maximum_count=1,
        amount_by_level={},
        amount_by_level_by_category={WorkerCategory.IMPIEGATO: amounts},
        counted_from_by_level=(
            {} if higher_counted_from is None else {"D": higher_counted_from}
        ),
        provenance=clinic.contract.ccnl.parameters.seniority_increments.provenance,
    )
    assert (
        _premium(_priced(_with_increments(clinic, increments), ("D", 78))) == expected
    )


def test_a_higher_base_with_less_cash_adds_nothing() -> None:
    """D2 with Table 2 earns 2,113.95, more than the 2,101.08 of DS."""
    ctx = _clinic("D2", roles=frozenset({"legacy_health_profession"}))
    assert _premium(_priced(ctx, ("DS", 1))) == Decimal("0.00")


def test_the_own_level_is_not_above_itself() -> None:
    """An equal base is no higher duty."""
    with pytest.raises(InvalidInputError, match="is not above") as error:
        _priced(_clinic(), ("C", 16))
    assert (error.value.field, error.value.feature) == (
        "PeriodFacts.ordinary_hours_worked.at_levels",
        "base_salary",
    )


def test_a_level_the_ccnl_lacks_is_unknown() -> None:
    """The error names the level and not a bare search failure."""
    with pytest.raises(UnknownLevelError) as error:
        _priced(_clinic(), ("ZZ", 16))
    assert (error.value.level_code, error.value.ccnl_id) == (
        "ZZ",
        "sanita-privata-aiop-aris",
    )


def test_a_monthly_paid_worker_of_an_hourly_ccnl_takes_no_level_hours() -> None:
    """An impiegato of the building cooperatives is not paid by the hour."""
    ctx = _context("edilizia-cooperative-ancpl", "3", full_week=40)
    assert ctx.proration.hourly is None
    with pytest.raises(InvalidInputError, match="does not pay the worker by the hour"):
        _priced(ctx, ("4", 16))


def _operaio(level: str, *, weekly: int | None = None) -> RunContext:
    return _context(
        "edilizia-ance",
        level,
        category=WorkerCategory.OPERAIO,
        weekly=weekly,
        full_week=40,
    )


def _stated(ctx: RunContext, level: str, hours: int) -> RunProration:
    """Return the proration of an operaio with 160 hours, ``hours`` at ``level``.

    Returns:
        The proration.
    """
    worked = ContributableHours(
        Decimal(160), at_levels=(LevelHours(level, Decimal(hours)),)
    )
    return services.with_level_hours(
        ctx.proration,
        replace(ctx.request, ordinary_hours_worked=worked),
        ctx.contract,
        ctx.worker_category,
        _REPO,
    )


@pytest.mark.parametrize(
    ("levels_in_contributable", "words"),
    [
        (True, "state them in ordinary_hours_worked, not in contributable_hours"),
        (False, "contributable_hours cannot say at which level they were worked"),
    ],
)
def test_only_ordinary_hours_can_describe_work_at_a_higher_level(
    *, levels_in_contributable: bool, words: str
) -> None:
    """Contribution hours are not a second source of hours priced by the level."""
    ctx = _operaio("3")
    level_hours = ContributableHours(
        Decimal(160), at_levels=(LevelHours("4", Decimal(40)),)
    )
    request = replace(
        ctx.request,
        ordinary_hours_worked=None if levels_in_contributable else level_hours,
        contributable_hours=level_hours
        if levels_in_contributable
        else ContributableHours(Decimal(160)),
    )
    with pytest.raises(InvalidInputError, match=words) as error:
        services.with_level_hours(
            ctx.proration, request, ctx.contract, ctx.worker_category, _REPO
        )
    assert error.value.field == "PeriodFacts.ordinary_hours_worked.at_levels"
    assert error.value.feature == "base_salary"


@pytest.mark.parametrize(
    ("ruleset_id", "rule_name"),
    [
        ("ccnl/edilizia-ance", "ccnl/edilizia-ance:hourly_pay.higher_duties"),
        (None, "ccnl/edilizia-ance:hourly_pay.higher_duties"),
        ("ccnl/ance-agreement", "ccnl/ance-agreement:hourly_pay.higher_duties"),
    ],
)
def test_the_hours_of_a_higher_level_are_priced_apart_under_their_clause(
    ruleset_id: str | None, rule_name: str
) -> None:
    """Level 4 hours of a level 3 operaio, on the divisor of the run."""
    basis_of = _stated(_with_ruleset_id(_operaio("3"), ruleset_id), "4", 40)
    assert basis_of.hourly is not None
    (level,) = basis_of.hourly.levels
    assert (level.level_code, level.hours, level.divisor) == (
        "4",
        Decimal(40),
        Decimal(173),
    )
    assert basis_of.rules[-1][0] == rule_name


def test_the_hour_of_the_own_level_pays_no_more_than_itself() -> None:
    """An equal hour is not a higher level."""
    with pytest.raises(InvalidInputError, match="pays no more than the level"):
        _stated(_operaio("3"), "3", 40)


def test_a_lower_hour_is_refused() -> None:
    """Level 2 pays less an hour than level 3."""
    with pytest.raises(InvalidInputError, match="pays no more than the level"):
        _stated(_operaio("3"), "2", 40)


@pytest.mark.parametrize(
    ("own", "stated", "weekly", "divisor"),
    [
        # The level stated sets its own 208 hours, halved on half a week.
        ("D2", "D1", 20, Decimal(104)),
        # A level without its own takes the 173 of the CCNL for a custode.
        ("D2", "3", None, Decimal(173)),
        # Neither sets one: the divisor of the run holds.
        ("3", "4", None, None),
    ],
    ids=["own-divisor-part-time", "custode-on-a-level-without", "neither"],
)
def test_the_hours_of_a_level_are_of_its_divisor(
    own: str, stated: str, weekly: int | None, divisor: Decimal | None
) -> None:
    """Edilizia ANCE Art. 11: 173 hours, 208 for the discontinui."""
    ctx = _operaio(own, weekly=weekly)
    level = ctx.contract.ccnl.level_by_code(stated)
    assert services._divisor(level, ctx.request, ctx.contract, _REPO) == divisor


@pytest.mark.parametrize(
    "impiegato_gap", [False, True], ids=["bundled", "other-category-gap"]
)
def test_the_printed_hour_is_cut_from_the_full_time_base(
    *, impiegato_gap: bool
) -> None:
    """1,519.10 / 173 = 8.7809..., cut to 8.780 on a part time too."""
    ctx = _context(
        "portieri-fabbricati-confedilizia",
        "B1",
        category=WorkerCategory.OPERAIO,
        weekly=24,
        full_week=48,
    )
    assert ctx.proration.hourly is not None
    assert getattr(ctx.proration.hourly, "base_hour", None) == Decimal("8.780")
    if impiegato_gap:
        # The operaio's printed rate does not require the missing impiegato increment.
        ctx = _with_impiegato_gap(ctx)
        basis = ctx.proration.hourly
        assert isinstance(basis, CountedHours)
        priced = services.with_level_hours(
            replace(ctx.proration, hourly=replace(basis, base_hour=None)),
            ctx.request,
            ctx.contract,
            ctx.worker_category,
            _REPO,
        )
        assert isinstance(priced.hourly, CountedHours)
        assert priced.hourly.base_hour == Decimal("8.780")


@pytest.mark.parametrize(
    "impiegato_gap", [False, True], ids=["bundled", "other-category-gap"]
)
def test_an_operaio_takes_no_scatto_on_the_hours_of_a_higher_level(
    *, impiegato_gap: bool
) -> None:
    """The building cooperatives pay the scatti to impiegati alone."""
    ctx = _context(
        "edilizia-cooperative-ancpl",
        "3",
        category=WorkerCategory.OPERAIO,
        full_week=40,
    )
    hired = date(2010, 1, 1)
    request = replace(
        ctx.request,
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    )
    ctx = replace(ctx, request=request)
    if impiegato_gap:
        # The own-level comparison needs no missing impiegato increment.
        ctx = _with_impiegato_gap(ctx)
    priced = _stated(ctx, "4", 40)
    assert priced.hourly is not None
    (level,) = priced.hourly.levels
    assert level.chain.seniority == 0


def test_the_higher_hourly_level_uses_its_own_seniority_start() -> None:
    """A test schedule counts level 3 from 2025 but all service at level 4."""
    ctx = _context(
        "edilizia-cooperative-ancpl",
        "3",
        category=WorkerCategory.OPERAIO,
        full_week=40,
    )
    increments = ctx.contract.ccnl.parameters.seniority_increments.model_copy(
        update={
            "counted_from_by_level": {"3": date(2025, 1, 1)},
            "excluded_categories": (),
        }
    )
    priced = _stated(_with_increments(ctx, increments), "4", 40)
    assert priced.hourly is not None
    (level,) = priced.hourly.levels
    # Three years since hire make one biennial increment at level 4.
    assert level.chain.seniority == Decimal("9.62")


def test_the_hourly_elements_of_the_province_follow_the_hours_of_each_level() -> None:
    """Bari pays its territorial indemnity per hour, at the rate of each level.

    120 hours are at level 1 and 40 at level 2.
    """
    request = replace(
        _operaio("1").request,
        work_province="IT-BA",
        ordinary_hours_worked=ContributableHours(
            Decimal(160), at_levels=(LevelHours("2", Decimal(40)),)
        ),
    )
    ctx = build_context(request, _REPO, bundled_policies())
    own, _ = base_chain(ctx.request, ctx.contract, ctx.worker_category)
    (level,) = ctx.proration.hourly.levels  # type: ignore[union-attr]
    paid = services.pay_stated_hours(own, ctx.request, ctx.proration, date(2026, 3, 1))

    def hourly_rate(chain: MonthlyPayChain) -> Decimal:
        element = next(a for a, _ in chain.allowances if a.code == "its")
        assert element.hourly is not None
        return element.hourly.value_at(date(2026, 3, 1))

    expected = money(120 * hourly_rate(own)) + money(40 * hourly_rate(level.chain))
    assert next(v for a, v in paid.allowances if a.code == "its") == expected
    # Allegato A: level 2's 1,307.31 / 173 is printed as 7.56 per hour.
    assert paid.base - own.base == Decimal("7.56") * 40


def test_the_premium_of_the_higher_hours_joins_the_pay_of_the_run() -> None:
    """39 h of 156 at D: (1,953.87 - 1,803.61) x 39 / 156 = 37.57."""
    ctx = _clinic()
    priced = _priced(ctx, ("D", 39))
    hours = ContributableHours(Decimal(156), at_levels=(LevelHours("D", Decimal(39)),))
    request = replace(ctx.request, ordinary_hours_worked=hours)
    own, _ = base_chain(request, ctx.contract, ctx.worker_category, part_time=False)

    paid = services.pay_stated_hours(own, request, priced, date(2026, 3, 1))

    assert priced.duty_pay is not None
    assert paid == replace(own, allowances=(*own.allowances, priced.duty_pay))
    assert paid.allowances[-1][1] == Decimal("37.57")


def test_an_hourly_ccnl_without_the_clause_takes_no_level_hours() -> None:
    """Portieri pay B1 by the hour and price no hour at another level."""
    ctx = _context(
        "portieri-fabbricati-confedilizia",
        "B1",
        category=WorkerCategory.OPERAIO,
        full_week=40,
    )

    with pytest.raises(InvalidInputError, match="no clause that pays hours") as error:
        _stated(ctx, "B2", 40)

    assert error.value.field == "PeriodFacts.ordinary_hours_worked.at_levels"
