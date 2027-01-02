"""The regular pay chain of a run: the month's, and the one of its ratei.

Every run is March 2026.  Servizi postali pay the scatti by category: level 3
operaio 49.70 and impiegato 56.86 every 24 months.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment, month_change
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.apprentice.inputs import (
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    HigherDuties,
    NoPensionFund,
    PensionFundEnrolment,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.chain.services import (
    base_chain,
    ratei_chain,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.promotion.inputs import SeniorityPromotion

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_REPO = bundled_repository()
_POSTAL = "servizi-postali-appalto-fise"


def _context(ccnl_id: str, level: str, **facts: object) -> RunContext:
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id=ccnl_id,
        level_code=level,
        opening_state=PeriodState.zero(),
        **facts,  # type: ignore[arg-type]
    )
    return build_context(request, _REPO, bundled_policies())


def _seniority(
    months: int,
    *,
    as_of: date = date(2026, 3, 1),
    birth_date: date | None = None,
    step_months_adjustment: int | None = None,
    promotion: SeniorityPromotion | None = None,
) -> SeniorityFact:
    return SeniorityFact(
        months=months,
        source=SenioritySource.EMPLOYER_RECORDS,
        as_of=as_of,
        birth_date=birth_date,
        step_months_adjustment=step_months_adjustment,
        promotion=promotion,
    )


def _amount(
    ccnl_id: str, level: str, category: WorkerCategory | None = None
) -> Decimal:
    rules = _REPO.load_ccnl(ccnl_id).parameters.seniority_increments
    table = (
        rules.amount_by_level
        if category is None
        else rules.amount_by_level_by_category[category]
    )
    return table[level].value_at(date(2026, 3, 1))


@pytest.mark.parametrize(
    ("category", "increments", "by_category"),
    [
        (None, Decimal(0), True),
        (WorkerCategory.OPERAIO, Decimal("49.70"), False),
    ],
    ids=["unknown-category", "operaio"],
)
def test_the_scatti_that_differ_by_category_need_it(
    category: WorkerCategory | None, increments: Decimal, by_category: bool
) -> None:
    """60 months: an operaio has his one increment, an unknown category none."""
    ctx = _context(_POSTAL, "3", category=category, seniority=_seniority(60))
    assert ctx.chain.seniority == increments
    assert ctx.chain.seniority_by_category is by_category


def test_a_part_time_of_unknown_category_without_scatti_is_paid_its_share() -> None:
    """No increment yet: both categories agree, on half the weekly hours."""

    def base(weekly: int) -> Decimal:
        return _context(
            _POSTAL,
            "3",
            seniority=_seniority(0),
            weekly_hours=WeeklyHours(Decimal(weekly)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
        ).chain.base

    assert abs(base(20) * 2 - base(40)) <= Decimal("0.01")


def test_the_age_rule_of_an_impiegato_counts_the_service_from_twenty() -> None:
    """Comunicazione: born January 2004, hired 2022, 50 months of service.

    From age 20 they are 26: one increment of the two.
    """
    ctx = _context(
        "comunicazione-artigianato-confartigianato",
        "3",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2022, 1, 1)),
        seniority=_seniority(50, birth_date=date(2004, 1, 1)),
    )
    assert ctx.chain.seniority == _amount(
        "comunicazione-artigianato-confartigianato", "3"
    )


def test_a_freeze_of_the_old_hires_reads_the_stated_months() -> None:
    """UNEBA art. 48, hire date unstated: 186 months less 31 frozen are four."""
    ctx = _context(
        "uneba-uneba", "4", seniority=_seniority(100, as_of=date(2019, 1, 1))
    )
    assert ctx.chain.seniority == 4 * _amount("uneba-uneba", "4")


def test_the_level_counts_its_seniority_from_its_own_day() -> None:
    """Portieri art. 129, A6 from December 2003: 267 months are seven scatti."""
    ctx = _context(
        "portieri-fabbricati-confedilizia",
        "A6",
        seniority=_seniority(0, as_of=date(2000, 1, 1)),
    )
    assert ctx.chain.seniority == 7 * _amount("portieri-fabbricati-confedilizia", "A6")


@pytest.mark.parametrize(
    ("hired", "paid"), [(date(2018, 1, 1), True), (date(2020, 1, 1), False)],
    ids=["hired-before", "hired-after"],
)  # fmt: skip
def test_the_scatti_closed_to_new_hires_go_by_the_hire_date(
    hired: date, paid: bool
) -> None:
    """CED: none for who is hired after 2018, whatever service is recognised."""
    ced = _REPO.load_ccnl("ced-assoced")
    ctx = _context(
        "ced-assoced",
        ced.levels[3].code,
        employment_period=EmploymentPeriod(hired),
        seniority=_seniority(120),
    )
    assert (ctx.chain.seniority > 0) is paid


@pytest.mark.parametrize(
    ("adjustment", "increments"), [(None, 0), (6, 1), (-7, 0)],
    ids=["none", "credited", "taken-off"],
)  # fmt: skip
def test_the_stated_adjustment_moves_the_month_of_the_scatto(
    adjustment: int | None, increments: int
) -> None:
    """Commercio: 30 months of 36, and 6 more reach the first."""
    ccnl = "commercio-confcommercio"
    ctx = _context(
        ccnl, "4", seniority=_seniority(30, step_months_adjustment=adjustment)
    )
    assert ctx.chain.seniority == increments * _amount(ccnl, "4")


def test_a_scatto_matured_from_january_is_not_paid_within_its_year() -> None:
    """Tecnologi: 72 months reached in 2026 are paid from January 2027."""
    ctx = _context("universita-tecnologi-aran", "TECNOLOGO", seniority=_seniority(73))
    assert ctx.chain.seniority == 0


def test_a_cash_role_is_paid_more_the_longer_the_desk() -> None:
    """Six hours at the desk are a fifth over five: 126.62 becomes 151.94."""
    ctx = _context(
        "bancari-abi",
        "QD4",
        roles=frozenset({"cash_a_busy"}),
        cash_duty_days=((Decimal(6), Decimal(6)),),
    )
    assert [v for a, v in ctx.chain.allowances if a.code == "CASH_A_BUSY"] == [
        Decimal("151.94")
    ]


def test_the_ratei_of_a_month_of_changing_hours_keep_the_category() -> None:
    """The one increment of 49.70 of an operaio, on the ratei of the leaver."""
    ctx = _context(
        _POSTAL,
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
    assert ctx.settlements
    assert ctx.ratei_chain.seniority == Decimal("49.70")


def test_a_promotion_in_the_month_keeps_the_category_and_the_full_time() -> None:
    """From postal operaio 4 to 3 on 16 March, half time, 60 months.

    Both levels keep the one increment of an operaio, the full time whole.
    """
    ctx = _context(
        _POSTAL,
        "3",
        category=WorkerCategory.OPERAIO,
        seniority=_seniority(60, promotion=SeniorityPromotion(date(2026, 3, 16), "4")),
        employment_period=EmploymentPeriod(date(2021, 3, 1)),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    old, new = ctx.month_chains.full_stretches
    assert (old.base, new.base) == (
        _base(_POSTAL, "4"),
        _base(_POSTAL, "3"),
    )
    assert old.seniority == _amount(_POSTAL, "4", WorkerCategory.OPERAIO)
    (_, old_part), _ = ctx.month_chains.stretches
    assert old_part.seniority == _amount(_POSTAL, "4", WorkerCategory.OPERAIO) / 2


@pytest.mark.parametrize(("convert", "kept"), [(False, 2), (True, 1)])
def test_converted_seniority_freezes_only_the_increments_already_matured(
    *, convert: bool, kept: int
) -> None:
    """Igiene ambientale art. 65 A bis: freeze at the conversion month, not today."""
    hired = date(2019, 3, 1)
    enrollment = PensionFundEnrolment(
        "PREVIAMBIENTE",
        Decimal("0.013"),
        tfr_to_fund=True,
        conventional_base=Decimal("2077.84"),
        seniority_to_fund=convert,
        seniority_converted_on=date(2024, 3, 1) if convert else None,
    )
    ctx = _context(
        "igiene-ambientale-utilitalia",
        "Q",
        pension_fund=enrollment,
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    )
    chain, _ = base_chain(ctx.request, ctx.contract, ctx.worker_category)
    # The worker had 60 months at conversion, 84 at payment: one vs two 36-month steps.
    assert chain.seniority == Decimal("39.17") * kept


@pytest.mark.parametrize("promotion", [False, True])
def test_dual_apprentice_ratei_take_accrual_hours_across_promotion(
    *, promotion: bool
) -> None:
    """Alimentari art. 21 B/C: ratei use accrued work hours on the applicable ladder."""
    hired = date(2025, 9, 1)
    seniority = _seniority(
        9,
        as_of=date(2026, 6, 1),
        promotion=SeniorityPromotion(date(2026, 6, 16), "3") if promotion else None,
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(60), subsector="carni"),
        period_id=PeriodId(2026, 6),
        payment_date=date(2026, 6, 27),
        ccnl_id="alimentari-federalimentare",
        level_code="2",
        category=WorkerCategory.OPERAIO,
        seniority=seniority,
        employment_period=EmploymentPeriod(hired, date(2026, 6, 30)),
        pension_fund=NoPensionFund(),
        contract_type=Apprentice(
            9,
            programme=ApprenticeshipProgramme.THIRD_LEVEL,
            programme_months=12,
            hours=DualHours(Decimal(60), Decimal(20), Decimal(80)),
            ratei_hours=DualHours(Decimal(0), Decimal(0), Decimal(100)),
        ),
    )
    ctx = build_context(request, _REPO, bundled_policies())
    change = month_change(request, ctx.contract.ccnl, RunKind.REGULAR)
    assert (change is not None) is promotion
    chain = ratei_chain(
        request, ctx.contract, ctx.worker_category, change, (ctx.chain, ctx.settlements)
    )
    # June 2026 ladder: level 2 trains at 3A (1746.84), the old level 3 at
    # 4 (1445.65). If promoted on the 16th, each side has 11 of 22 workdays.
    current, old = Decimal("1746.84"), Decimal("1445.65")
    expected = (
        sum(
            (base / 2).quantize(Decimal("0.01"), ROUND_HALF_UP)
            for base in (current, old)
        )
        if promotion
        else current
    )
    assert chain.base == expected


def _base(ccnl_id: str, level: str) -> Decimal:
    found = _REPO.load_ccnl(ccnl_id).level_by_code(level)
    return found.base_salary.value_at(date(2026, 3, 1))


def test_the_level_left_by_a_promotion_keeps_its_full_cadence() -> None:
    """120 months pay three QD2 steps; only the move to QD3 resets them."""
    ctx = _context(
        "bancari-abi",
        "QD3",
        employment_period=EmploymentPeriod(date(2016, 3, 1)),
        seniority=_seniority(
            120, promotion=SeniorityPromotion(date(2026, 3, 16), "QD2")
        ),
    )
    (_, before), (_, after) = ctx.month_chains.stretches
    assert (before.seniority, after.seniority) == (Decimal("148.62"), Decimal(0))


def test_qd4_inherits_the_qd3_clock_in_a_split_month() -> None:
    """A 2022 QD3 nomination earns 109.61 on either side of the QD4 move."""
    ctx = _context(
        "bancari-abi",
        "QD4",
        employment_period=EmploymentPeriod(date(2016, 3, 1)),
        seniority=_seniority(
            120,
            promotion=SeniorityPromotion(
                date(2026, 3, 16),
                "QD3",
                earlier=SeniorityPromotion(date(2022, 3, 1), "QD2"),
            ),
        ),
    )
    (_, before), (_, after) = ctx.month_chains.stretches
    assert (before.seniority, after.seniority) == (Decimal("109.61"),) * 2


def test_each_portiere_profile_counts_service_from_its_own_floor() -> None:
    """Art. 129: A5 counts from hire in 1995; A6 only from December 2003."""
    hired = date(1995, 1, 1)
    ctx = _context(
        "portieri-fabbricati-confedilizia",
        "A6",
        employment_period=EmploymentPeriod(hired),
        seniority=_seniority(
            0, as_of=hired, promotion=SeniorityPromotion(date(2026, 3, 16), "A5")
        ),
    )
    (_, before), (_, after) = ctx.month_chains.stretches
    assert (before.seniority, after.seniority) == (Decimal("95.50"), Decimal("70.00"))
    assert tuple(c.seniority for c in ctx.month_chains.full_stretches) == (
        Decimal("95.50"),
        Decimal("70.00"),
    )


def test_the_old_fipe_chain_does_not_apply_the_current_promotion() -> None:
    """The March 10 anniversary earns no second payable step on level 5 in March."""
    hired = date(2018, 3, 10)
    ctx = _context(
        "pubblici-esercizi-fipe-angem",
        "4",
        employment_period=EmploymentPeriod(hired),
        seniority=_seniority(
            0, as_of=hired, promotion=SeniorityPromotion(date(2026, 3, 16), "5")
        ),
    )
    (_, before), _ = ctx.month_chains.stretches
    assert before.seniority == Decimal("32.54")


def test_the_ratei_of_a_capped_apprentice_are_paid_at_the_capped_pay() -> None:
    """Pulizia artigianato art. 58: the net cap holds on the leaver's ratei."""
    ctx = _context(
        "pulizia-artigianato-confartigianato",
        "5",
        category=WorkerCategory.OPERAIO,
        contract_type=Apprentice(
            months_elapsed=47,
            track="1-gruppo-4anni-L5",
            training_ends_on=date(2026, 6, 30),
        ),
        employment_period=EmploymentPeriod(date(2022, 3, 1), date(2026, 3, 31)),
    )
    assert ctx.settlements
    assert ctx.ratei_chain == ctx.chain
    assert ctx.chain.base < _base("pulizia-artigianato-confartigianato", "5")


def test_a_rider_reaches_the_middle_step_from_the_day_it_was_due() -> None:
    """Logistica viaggiante: L116 six months after an L110 of 1 June 2025."""
    ctx = _context(
        "logistica-trasporto-confetra-viaggiante",
        "L110",
        level_started_on=date(2025, 6, 1),
        employment_period=EmploymentPeriod(date(2025, 6, 1)),
    )
    assert ctx.contract.level.code == "L116"
    assert ctx.chain.base == _base("logistica-trasporto-confetra-viaggiante", "L116")


def test_a_fourteenth_paid_in_advance_counts_the_seniority_from_the_hire() -> None:
    """Autoferrotranvieri: the wage of June, the service of a hire of August.

    Nobody hired in August has served before it: no increment, no refusal.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=12),
        payment_date=date(2026, 12, 18),
        ccnl_id="autoferrotranvieri-internavigatori",
        level_code="140",
        opening_state=PeriodState.zero(),
        run=PayrollRun.fourteenth(2026, 12),
        employment_period=EmploymentPeriod(date(2026, 8, 1)),
        seniority=_seniority(0, as_of=date(2026, 8, 1)),
    )
    ctx = build_context(request, _REPO, bundled_policies())
    assert ctx.contract.tctx.pay == date(2026, 6, 1)
    assert ctx.chain.seniority == 0


def test_the_ratei_of_a_leaver_hold_the_duties_of_the_last_day() -> None:
    """Unimatica art. 37: duties from the 28th, after the payment of the 27th."""

    def ratei(*, duties: bool) -> Decimal:
        unimatica = _REPO.load_ccnl("informatica-pmi-unimatica")
        contract, higher = unimatica.levels[2].code, unimatica.levels[4].code
        half = WeeklyHours(Decimal(20))
        ctx = _context(
            "informatica-pmi-unimatica",
            contract,
            employment_period=EmploymentPeriod(date(2020, 1, 1), date(2026, 3, 31)),
            month_segments=(
                MonthSegment(date(2026, 3, 1), contract, WeeklyHours(Decimal(40))),
                MonthSegment(date(2026, 3, 16), contract, half),
            ),
            weekly_hours=half,
            higher_duties=(
                (HigherDuties(higher, date(2026, 3, 28), date(2026, 3, 31)),)
                if duties
                else ()
            ),
        )
        chain = ctx.ratei_chain
        return chain.base + chain.allowances_total

    assert ratei(duties=True) > ratei(duties=False)


@pytest.mark.parametrize("stretches", [True, False])
def test_the_ratei_of_a_promoted_leaver_are_of_the_last_level(
    *, stretches: bool
) -> None:
    """Commercio, level 4 to 3 on 16 March, out on the 31st: 1981.84 a month.

    The month pays a mix of the two levels; its ratei are of level 3, whether
    the promotion is stated as such or as two stretches of the month.
    """
    full = WeeklyHours(Decimal(40))
    facts: dict[str, object] = (
        {
            "month_segments": (
                MonthSegment(date(2026, 3, 1), "4", full),
                MonthSegment(date(2026, 3, 16), "3", full),
            )
        }
        if stretches
        else {
            "seniority": _seniority(
                14, promotion=SeniorityPromotion(date(2026, 3, 16), "4")
            )
        }
    )
    chain = _context(
        "commercio-confcommercio",
        "3",
        employment_period=EmploymentPeriod(date(2025, 1, 1), date(2026, 3, 31)),
        weekly_hours=full,
        **facts,
    ).ratei_chain
    monthly = chain.base + chain.seniority + chain.allowances_total
    assert monthly == Decimal("1981.84")


def test_the_level_left_keeps_the_cadence_its_own_nomination_restarted() -> None:
    """Bancari: named QD3 in January 2024, QD4 on 16 March 2026.

    QD3 counts from its nomination: 26 months, short of the first step.
    """
    ctx = _context(
        "bancari-abi",
        "QD4",
        employment_period=EmploymentPeriod(date(2016, 3, 1)),
        seniority=_seniority(
            120,
            promotion=SeniorityPromotion(
                date(2026, 3, 16),
                "QD3",
                SeniorityPromotion(date(2024, 1, 1), "3A4"),
            ),
        ),
    )
    (_, before), _ = ctx.month_chains.stretches
    assert before.seniority == 0
