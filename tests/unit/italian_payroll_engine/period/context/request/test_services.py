"""What a run is resolved into before any step computes it.

Every run is in 2026, paid on the 18th of its month.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent, ArrearsEvent, BonusEvent
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.schedule.models import (
    AccrualWindow,
    ExtraMonthKind,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    ContributableHours,
    EmploymentPeriod,
    LevelHours,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_REPO = bundled_repository()


def _context(ccnl_id: str, level: str, month: int = 3, **facts: object) -> RunContext:
    facts.setdefault("opening_state", PeriodState.zero())
    facts.setdefault("employer", EmployerProfile(headcount=Headcount(50)))
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=month),
        payment_date=date(2026, month, 18),
        ccnl_id=ccnl_id,
        level_code=level,
        **facts,  # type: ignore[arg-type]
    )
    return build_context(request, _REPO, bundled_policies())


def _seniority(months: int, **facts: object) -> SeniorityFact:
    return SeniorityFact(
        months=months,
        source=SenioritySource.EMPLOYER_RECORDS,
        as_of=date(2026, 3, 1),
        **facts,  # type: ignore[arg-type]
    )


def test_a_category_the_level_does_not_admit_is_refused() -> None:
    """Level 7 of the multiservizi is of impiegati alone."""
    with pytest.raises(InvalidInputError, match="category"):
        _context("multiservizi-anip", "7", category=WorkerCategory.OPERAIO)


@pytest.mark.parametrize("month", [5, 6, 7])
def test_equalisation_is_appended_only_in_the_june_pay(month: int) -> None:
    """Federmeccanica art. 13: EUR 485 times the previous year's ten months."""
    stated = BonusEvent(date(2026, month, 5), Decimal(40))
    ctx = _context(
        "metalmeccanico-federmeccanica",
        "C3",
        month,
        employer=EmployerProfile(headcount=Headcount(20), second_level_premium=False),
        employment_period=EmploymentPeriod(date(2025, 3, 10)),
        events=(stated,),
    )
    assert ctx.request.events[0] == stated
    extra = ctx.request.events[1:]
    if month == 6:
        (bonus,) = extra
        assert isinstance(bonus, BonusEvent)
        assert bonus.amount == (Decimal(485) * 10 / 12).quantize(
            Decimal("0.01"), ROUND_HALF_UP
        )
        assert (bonus.event_date.year, bonus.event_date.month) == (2026, 6)
    else:
        assert extra == ()


def test_context_appends_the_july_una_tantum_in_two_tax_year_shares() -> None:
    """Autostrade renewal, pp. 49-50: level C gets EUR 700 over 12 months."""
    stated = BonusEvent(date(2026, 7, 9), Decimal(40))
    ctx = _context(
        "autostrade-trafori",
        "C",
        7,
        employer=EmployerProfile(headcount=Headcount(50), subsector="sezione_1"),
        employment_period=EmploymentPeriod(date(2025, 7, 1)),
        una_tantum_reduced_months=Decimal(0),
        events=(stated,),
    )
    original, previous, current = ctx.request.events
    assert original == stated
    assert isinstance(previous, ArrearsEvent)
    assert isinstance(current, ArrearsEvent)
    assert previous.amount == current.amount == Decimal(700) * 6 / 12
    assert previous.reference_period == PeriodId(2025, 12)
    assert current.reference_period == PeriodId(2026, 6)
    assert previous.in_tfr_base is current.in_tfr_base is False


def _absence(reason: str) -> AbsenceEvent:
    return AbsenceEvent(
        event_date=date(2026, 3, 10), hours=Decimal(8), reason=reason
    )  # fmt: skip


def test_a_leave_the_ccnl_keeps_out_of_the_accrual_is_marked() -> None:
    """Autoscuole: a leave for drug rehabilitation suspends the accrual."""
    ctx = _context("autoscuole-unasca", "3", events=(_absence("drug_rehabilitation"),))
    (event,) = ctx.request.events
    assert isinstance(event, AbsenceEvent)
    assert event.suspends_accrual is True


def test_a_clause_for_operai_admits_a_declared_operaio() -> None:
    """The unannounced interruption of work is for operai alone."""
    ctx = _context(
        "multiservizi-anip",
        "2",
        category=WorkerCategory.OPERAIO,
        events=(_absence("work_interruption_unannounced"),),
    )
    assert len(ctx.request.events) == 1


def test_a_clause_for_a_role_admits_who_holds_it() -> None:
    """The interruption of the cotton mills is for their printers."""
    ctx = _context(
        "tessile-smi",
        "3",
        roles=frozenset({"cotton_cylinder_printer"}),
        events=(_absence("cotton_employer_interruption"),),
    )
    assert len(ctx.request.events) == 1


def test_the_policies_read_the_agreement_and_the_gross_of_the_year() -> None:
    """The sector is that of the CCNL, the gross that of the opening state."""
    zero = PeriodState.zero()
    earnings = replace(zero.cash.earnings, gross=Decimal(1234))
    opening = replace(zero, cash=replace(zero.cash, earnings=earnings))
    context = _context("commercio-confcommercio", "4", opening_state=opening)
    policy = context.policy_context
    ccnl = _REPO.load_ccnl("commercio-confcommercio")
    assert (policy.ccnl_id, policy.sector, policy.gross_ytd) == (
        "commercio-confcommercio",
        ccnl.meta.tax_sector,
        Decimal(1234),
    )


def test_a_completed_training_keeps_the_apprentice_and_its_cap() -> None:
    """Training over on 31 December 2025: the run is of a qualified worker.

    The apprentice is kept for the decisions, and the net cap that goes on
    with the lower contributions still scales the pay.
    """
    apprentice = Apprentice(months_elapsed=46, training_ends_on=date(2025, 12, 31))
    ctx = _context(
        "acconciatura-estetica-confartigianato",
        "3",
        contract_type=apprentice,
        employment_period=EmploymentPeriod(date(2022, 3, 1)),
    )
    assert ctx.completed_apprentice == apprentice
    assert ctx.apprenticeship is not None


def test_a_training_over_before_the_count_starts_freezes_no_seniority() -> None:
    """Pulizia artigianato: it ends before 2026 and the CCNL counts it."""
    ctx = _context(
        "pulizia-artigianato-confartigianato",
        "4",
        category=WorkerCategory.OPERAIO,
        contract_type=Apprentice(
            months_elapsed=46, training_ends_on=date(2025, 12, 31)
        ),
        employment_period=EmploymentPeriod(date(2022, 3, 1)),
    )
    assert ctx.contract.ccnl.parameters.seniority_increments.freezes == ()


def test_the_elements_left_out_for_an_unknown_agreement_are_all_named() -> None:
    """Uniontessile owes two elements in June."""
    ctx = _context(
        "tessile-pmi-uniontessile",
        "3",
        month=6,
        employment_period=EmploymentPeriod(date(2021, 2, 1)),
    )
    assert set(ctx.contract.premium_unknown) >= {
        "elemento_garanzia_retributiva",
        "indennita_sostitutiva",
    }


def test_the_ratei_to_come_follow_the_clause_of_the_category() -> None:
    """Hired on 18 January: 14 days are a month for the operai of the laundries.

    So the operaio's tredicesima of December holds one twelfth more than the
    impiegato's, who needs 15 days.
    """

    def upcoming(category: WorkerCategory) -> Decimal:
        return _context(
            "lavanderie-industriali-assosistema",
            "A1",
            category=category,
            employment_period=EmploymentPeriod(date(2026, 1, 18)),
        ).upcoming_gross

    chain = _context(
        "lavanderie-industriali-assosistema", "A1", category=WorkerCategory.OPERAIO
    ).chain
    month = chain.base + chain.seniority + chain.allowances_total
    gap = upcoming(WorkerCategory.OPERAIO) - upcoming(WorkerCategory.IMPIEGATO)
    assert abs(gap - month / 12) <= Decimal("0.01")


def test_a_fourteenth_paid_in_advance_covers_the_calendar_year() -> None:
    """Paid in June for the year: a hire of 1 January has it whole."""

    def upcoming(hired: date) -> Decimal:
        return _context(
            "autoferrotranvieri-internavigatori",
            "100",
            employment_period=EmploymentPeriod(hired),
        ).upcoming_gross

    assert upcoming(date(2026, 1, 1)) == upcoming(date(2020, 1, 1))


def test_the_extra_pay_received_on_entry_lowers_the_fourteenth_to_come() -> None:
    """Art. 143: 100 a month of it leaves the June fourteenth 100 lower."""

    def upcoming(prior: int) -> Decimal:
        return _context(
            "commercio-confcommercio",
            "4",
            employment_period=EmploymentPeriod(date(2020, 1, 1)),
            prior_extra_month_amount=Decimal(prior),
        ).upcoming_gross

    assert upcoming(0) - upcoming(100) == Decimal(100)


def test_a_thirteenth_asks_no_hours_for_an_hourly_allowance() -> None:
    """The baby sitter's allowance per hour is of the months worked."""
    ctx = _context(
        "lavoro-domestico-non-convivente",
        "BS",
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        roles=frozenset({"baby_sitter_under_6"}),
        weekly_hours=WeeklyHours(Decimal(20)),
    )
    assert ctx.chain.base > 0


def test_a_termination_run_pays_the_allowance_on_the_hours_stated() -> None:
    """The run that closes the employment pays the month as a regular one."""

    def allowance(run: PayrollRun) -> Decimal:
        chain = _context(
            "lavoro-domestico-non-convivente",
            "BS",
            run=run,
            roles=frozenset({"baby_sitter_under_6"}),
            weekly_hours=WeeklyHours(Decimal(20)),
            contributable_hours=ContributableHours(Decimal(80)),
            employment_period=EmploymentPeriod(date(2025, 1, 1), date(2026, 3, 31)),
        ).chain
        return chain.allowances_total

    closing = PayrollRun(run_kind=RunKind.TERMINATION, month=3, year=2026)
    assert allowance(closing) == allowance(PayrollRun.regular(2026, 3)) > 0


def test_a_rate_of_a_later_cohort_is_not_paid_to_an_earlier_hire() -> None:
    """UNEBA: the flexibility of home care is for those hired after 13/2/2020."""

    def codes(hired: date) -> list[str]:
        ctx = _context(
            "uneba-uneba",
            "4S",
            roles=frozenset({"assistenza_domiciliare"}),
            presence_days=10,
            employment_period=EmploymentPeriod(hired),
        )
        return [a.code for a, _ in ctx.chain.allowances]

    assert "FLESSIBILITA_DOMICILIARE" in codes(date(2021, 1, 1))
    assert "FLESSIBILITA_DOMICILIARE" not in codes(date(2019, 1, 1))


def test_a_rate_on_the_minimum_divides_it_by_the_days_of_the_week() -> None:
    """Multiservizi: 15% of a day of the minimum, 1/26 of it on six days."""
    ctx = _context(
        "multiservizi-anip",
        "2",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"lavoro_disagiato"}),
        presence_days=10,
        full_time_week_days=6,
    )
    day = (ctx.chain.base * Decimal("0.15") / 26).quantize(Decimal("0.01"))
    assert [v for a, v in ctx.chain.allowances if a.code == "HARDSHIP"] == [day * 10]


def test_the_cash_duty_of_a_bank_is_paid_on_the_days_and_grade_stated() -> None:
    """Ten days at the desk for five hours earn the daily rate ten times."""
    ctx = _context(
        "bancari-abi",
        "3A4",
        roles=frozenset({"cash_duty_a_busy"}),
        cash_duty_days=((Decimal(5), Decimal(5)),) * 10,
    )
    assert any(a.code.endswith("_DUTY") and v > 0 for a, v in ctx.chain.allowances)


def test_the_months_a_vertical_part_time_skips_are_not_projected() -> None:
    """August not worked: a month of 2158.26 and a twelfth of it, 179.85, less."""
    pattern = WorkPattern(months=frozenset(range(1, 13)) - {8})
    whole = _context("metalmeccanico-federmeccanica", "C3")
    part = _context("metalmeccanico-federmeccanica", "C3", work_pattern=pattern)
    assert whole.upcoming_gross - part.upcoming_gross == Decimal("2338.11")


def test_the_percentages_of_a_month_not_worked_are_not_projected() -> None:
    """Edilizia ANCE, by the hour: ten of the eleven other months."""
    pattern = WorkPattern(months=frozenset(range(1, 13)) - {8})
    operaio = WorkerCategory.OPERAIO
    whole = _context("edilizia-ance", "2", category=operaio).upcoming_gross
    part = _context(
        "edilizia-ance", "2", category=operaio, work_pattern=pattern
    ).upcoming_gross
    assert part * 11 == whole * 10


def test_a_custode_on_a_level_without_a_divisor_takes_that_of_the_ccnl() -> None:
    """Edilizia ANCE art. 11: D2 is of 208 hours, level 3 of the 173 of the CCNL."""
    ctx = _context(
        "edilizia-ance",
        "D2",
        category=WorkerCategory.OPERAIO,
        ordinary_hours_worked=ContributableHours(
            Decimal(200), at_levels=(LevelHours("3", Decimal(40)),)
        ),
    )
    assert ctx.proration.hourly is not None
    (level,) = ctx.proration.hourly.levels
    assert level.divisor == Decimal(173)


def test_the_ratei_of_a_month_of_changing_hours_keep_the_category() -> None:
    """Postal operai of level 3: 60 months are two increments of 49.70."""
    ctx = _context(
        "servizi-postali-appalto-fise",
        "3",
        category=WorkerCategory.OPERAIO,
        seniority=_seniority(60),
        employment_period=EmploymentPeriod(date(2021, 3, 1), date(2026, 3, 31)),
        month_segments=(
            MonthSegment(date(2026, 3, 1), "3", WeeklyHours(Decimal(40))),
            MonthSegment(date(2026, 3, 16), "3", WeeklyHours(Decimal(20))),
        ),
        weekly_hours=WeeklyHours(Decimal(20)),
    )
    assert ctx.ratei_chain.seniority > 0


def test_the_shift_indemnity_of_a_half_year_is_whole_on_six_months_of_shifts() -> None:
    """Lubrificanti, level F: 18.5% of 2,123.00 is 392.76 a month.

    Hired on 1 July, the tredicesima matures six twelfths: eight months on
    shifts cover them, so it pays half of the indemnity.
    """
    ctx = _context(
        "chimica-farmaceutica-federchimica",
        "F",
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        employer=EmployerProfile(headcount=Headcount(50), subsector="lubrificanti"),
        employment_period=EmploymentPeriod(date(2026, 7, 1)),
        roles=frozenset({"turno_3x7"}),
        thirteenth_shift_months=8,
    )
    assert [v for a, v in ctx.chain.allowances if a.code == "INDENNITA_TURNO_3X7"] == [
        Decimal("196.38")
    ]


def test_the_percentage_of_a_role_is_projected_on_the_months_to_come() -> None:
    """The railway track operai earn 15% more on the hours still to be paid."""

    def upcoming(roles: frozenset[str]) -> Decimal:
        return _context(
            "edilizia-ance",
            "2",
            category=WorkerCategory.OPERAIO,
            roles=roles,
            ordinary_hours_worked=ContributableHours(Decimal(160)),
        ).upcoming_gross

    assert upcoming(frozenset({"armamento_ferroviario"})) > upcoming(frozenset())


def test_the_extra_pay_of_entry_lowers_half_a_fourteenth_by_half() -> None:
    """Art. 143: six twelfths accrued take six twelfths of 100 off."""
    half = ExtraMonthAccrual(
        kind=ExtraMonthKind.FOURTEENTH,
        window=AccrualWindow(date(2025, 7, 1), date(2025, 7, 1), date(2026, 6, 30)),
        months=6,
    )

    def base(prior: int) -> Decimal:
        return _context(
            "commercio-confcommercio",
            "4",
            month=6,
            run=PayrollRun.fourteenth(2026, 6),
            employment_period=EmploymentPeriod(date(2020, 1, 1)),
            prior_extra_month_amount=Decimal(prior),
            extra_month_accrual=half,
        ).chain.base

    assert base(0) - base(100) == Decimal(50)
