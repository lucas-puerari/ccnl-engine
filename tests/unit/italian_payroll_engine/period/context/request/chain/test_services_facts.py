"""The facts of the request each chain of a month is priced on.

Every run is March 2026, paid on the 27th.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.change.rules import month_change
from italian_payroll_engine.employment.apprentice.inputs import (
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.inputs import (
    Apprentice,
    EarnedIncrements,
    EmploymentPeriod,
    LodgingHeating,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    ServiceLodging,
    SharedWeeklyHours,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.chain.services import ratei_chain
from italian_payroll_engine.run.models import RunKind
from tests.unit.italian_payroll_engine.builders import run_context

_POSTAL = "servizi-postali-appalto-fise"
_MARCH = date(2026, 3, 1)


def _fact(
    months: int,
    *,
    as_of: date = _MARCH,
    earned: EarnedIncrements | None = None,
    promotion: SeniorityPromotion | None = None,
    career_months: int | None = None,
) -> SeniorityFact:
    return SeniorityFact(
        months,
        as_of,
        SenioritySource.EMPLOYER_RECORDS,
        earned=earned,
        promotion=promotion,
        career_months=career_months,
    )


def test_a_part_time_of_unknown_category_is_not_paid_the_full_time() -> None:
    """Categories differ on the scatti: half of the 1509.09 minimum."""
    ctx = run_context(
        _POSTAL,
        "3",
        seniority=_fact(60),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert ctx.chain.seniority_by_category
    assert ctx.chain.base == Decimal("754.55")


def test_an_unknown_category_keeps_the_increments_of_a_single_table() -> None:
    """Comunicazione: without a category no age rule, 50 months are two steps.

    The level has one amount, 13.43, whatever the category: it is not dropped
    although an impiegato born in 2004 would have one step.
    """
    fact = SeniorityFact(
        50, _MARCH, SenioritySource.EMPLOYER_RECORDS, birth_date=date(2004, 1, 1)
    )
    ctx = run_context(
        "comunicazione-artigianato-confartigianato",
        "3",
        employment_period=EmploymentPeriod(date(2022, 1, 1)),
        seniority=fact,
    )

    assert ctx.chain.seniority == Decimal("26.86")
    assert not ctx.chain.seniority_by_category


def test_a_stated_award_of_unknown_category_is_not_paid() -> None:
    """The categories add different steps to it: neither amount is chosen."""
    earned = EarnedIncrements(1, Decimal("49.70"))

    ctx = run_context(
        _POSTAL, "3", seniority=_fact(60, as_of=date(2025, 1, 1), earned=earned)
    )

    assert ctx.chain.seniority == 0
    assert ctx.chain.seniority_by_category


def test_a_stated_award_adds_the_steps_of_the_restarted_clock() -> None:
    """Named QD3 in February 2022: 47 months in January 2026, 49 in March.

    The first step, of month 48, is new since the award, though the service of
    120 months completed none between the two days.
    """
    nomination = SeniorityPromotion(date(2022, 2, 1), "3A4")
    ctx = run_context(
        "bancari-abi",
        "QD3",
        employment_period=EmploymentPeriod(date(2016, 1, 1)),
        seniority=_fact(
            120,
            as_of=date(2026, 1, 1),
            earned=EarnedIncrements(1, Decimal("100.00")),
            promotion=nomination,
        ),
    )

    assert ctx.chain.seniority == Decimal("209.61")


def test_the_level_left_is_read_on_its_own_clock() -> None:
    """3A4 named from 3A3 in 2024, QD3 on 16 March: 3A4 has no restart.

    Its 120 months keep three steps of 49.54; QD3's clock would leave 26 months
    and none.
    """
    earlier = SeniorityPromotion(date(2024, 1, 1), "3A3")
    ctx = run_context(
        "bancari-abi",
        "QD3",
        employment_period=EmploymentPeriod(date(2016, 3, 1)),
        seniority=_fact(
            120, promotion=SeniorityPromotion(date(2026, 3, 16), "3A4", earlier)
        ),
    )

    (_, before), _ = ctx.month_chains.stretches

    assert before.seniority == Decimal("148.62")


def test_an_allowance_of_the_months_on_the_level_reads_their_start() -> None:
    """ANIA functionaries: the allowance is banded by the time at the level."""

    def codes(started: date | None) -> set[str]:
        ctx = run_context(
            "assicurazioni-ania",
            "L7",
            roles=frozenset({"funzionario_senior"}),
            level_started_on=started,
        )
        return {a.code for a, _ in ctx.chain.allowances if "_SENIOR_CL" in a.code}

    assert codes(None) == set()
    assert "IND_FUNZ_2D_SENIOR_CL3" in codes(date(2019, 3, 1))


@pytest.mark.parametrize(
    ("career", "paid"), [(None, "isq"), (144, "isq_12")], ids=["service", "career"]
)
def test_an_allowance_of_the_career_reads_its_months(
    career: int | None, paid: str
) -> None:
    """Farmacie Q2: the higher amount from 12 years of career, not of service."""
    ctx = run_context(
        "farmacie-private-h121", "Q2", seniority=_fact(12, career_months=career)
    )

    codes = [a.code for a, _ in ctx.chain.allowances if a.code.startswith("isq")]

    assert codes == [paid]


def test_each_worker_of_a_shared_job_takes_the_share_of_their_hours() -> None:
    """Domestic work art. 8: 15 of the 30 hours are half of the job's 702.25."""

    def base(weekly: WeeklyHours) -> Decimal:
        ctx = run_context(
            "lavoro-domestico-convivente-orario-ridotto", "B", weekly_hours=weekly
        )
        return ctx.chain.base

    shared = base(SharedWeeklyHours(Decimal(15), job_hours=Decimal(30)))

    assert shared == Decimal("351.13")


def test_the_lodging_of_a_hire_month_is_of_the_days_housed() -> None:
    """Portieri A2: hired on 16 March, housed from the 24th.

    14 of 26 days are paid in the hire month and 8 of its 16 days of
    employment are housed: 19.34, 1.72 and 1.72 x 14/26 x 8/16.  The
    probation's 66.40 is paid for the half not housed.
    """
    ctx = run_context(
        "portieri-fabbricati-confedilizia",
        "A2",
        employment_period=EmploymentPeriod(date(2026, 3, 16)),
        service_lodging=ServiceLodging(
            LodgingHeating.CENTRAL, lodging_from=date(2026, 3, 24)
        ),
    )

    values = {a.code: v for a, v in ctx.chain.allowances if a.lodging is not None}

    assert values == {
        "ALLOGGIO_TFR": Decimal("5.21"),
        "ENERGIA_TFR": Decimal("0.46"),
        "RISCALDAMENTO_TFR": Decimal("0.46"),
        "ALLOGGIO_PROVA": Decimal("33.20"),
    }


def _dual(ratei_hours: DualHours | None) -> Apprentice:
    return Apprentice(
        9,
        programme=ApprenticeshipProgramme.THIRD_LEVEL,
        programme_months=12,
        hours=DualHours(Decimal(60), Decimal(20), Decimal(80)),
        ratei_hours=ratei_hours,
    )


def test_a_dual_settlement_without_its_hours_names_the_agreement() -> None:
    """Alimentari third level, leaver of June: the hours of the ratei."""
    ctx = run_context(
        "alimentari-federalimentare",
        "2",
        month=6,
        category=WorkerCategory.OPERAIO,
        seniority=_fact(9, as_of=date(2026, 6, 1)),
        employment_period=EmploymentPeriod(date(2025, 9, 1), date(2026, 6, 30)),
        contract_type=_dual(DualHours(Decimal(0), Decimal(0), Decimal(100))),
    )
    request = replace(ctx.request, contract_type=_dual(None))
    change = month_change(request, ctx.contract.ccnl, RunKind.REGULAR)

    with pytest.raises(MissingRequiredFactError) as raised:
        ratei_chain(
            request,
            ctx.contract,
            ctx.worker_category,
            change,
            (ctx.chain, ctx.settlements),
        )

    assert raised.value.ruleset == "alimentari-federalimentare"
