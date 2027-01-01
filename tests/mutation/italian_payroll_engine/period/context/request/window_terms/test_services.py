"""The pay each extra month a termination liquidates is valued at.

Every run ends the employment in July 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.schedule.models import (
    AccrualWindow,
    ExtraMonthKind,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.context.request.window_terms.services import (
    window_chains,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.promotion.inputs import SeniorityPromotion
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_REPO = bundled_repository()


def _leaver(ccnl_id: str, level: str, **facts: object) -> RunContext:
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=7),
        payment_date=date(2026, 7, 27),
        ccnl_id=ccnl_id,
        level_code=level,
        opening_state=PeriodState.zero(),
        employment_period=EmploymentPeriod(date(2024, 1, 1), date(2026, 7, 31)),
        **facts,  # type: ignore[arg-type]
    )
    return build_context(request, _REPO, bundled_policies())


def test_each_extra_month_holds_the_stated_averages_of_its_kind() -> None:
    """ASSIV: deferred overtime in both, the GPG allowances in the 13th only.

    The GPG average is left out of the TFR, the supplementary one is not.
    """
    ctx = _leaver(
        "vigilanza-privata-assiv",
        "4",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"gpg_night_road", "gpg_risk_road"}),
        thirteenth_presence_average=Decimal("87.30"),
        supplementary_average=Decimal(40),
    )
    held = {
        s.kind: [
            (a.code, value, a.tfr_relevant)
            for a, value in chain.allowances
            if a.code.endswith("average")
        ]
        for s, chain in zip(ctx.settlements, window_chains(ctx), strict=True)
    }
    assert held == {
        ExtraMonthKind.THIRTEENTH: [
            ("supplementary_average", Decimal(40), True),
            ("thirteenth_presence_average", Decimal("87.30"), False),
        ],
        ExtraMonthKind.FOURTEENTH: [("supplementary_average", Decimal(40), True)],
    }


def test_a_producer_takes_the_annual_floor_in_each_extra_month() -> None:
    """The yearly average of 2,000 is over the level minimum: it alone is paid."""
    ctx = _leaver(
        "vigilanza-privata-assiv",
        "4",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"produttore_esattore"}),
        commission=CommissionFacts(
            fixed_part=Decimal(1000), year_average=Decimal(2000)
        ),
    )
    assert [(c.base, c.seniority, c.allowances) for c in window_chains(ctx)] == [
        (Decimal(2000), Decimal(0), ())
    ] * len(ctx.settlements)


def _window(first: date, last: date) -> ExtraMonthAccrual:
    return ExtraMonthAccrual(
        kind=ExtraMonthKind.FOURTEENTH,
        window=AccrualWindow(first, first, last),
        months=12,
    )


def _base(level: str) -> Decimal:
    ccnl = _REPO.load_ccnl("commercio-confcommercio")
    return ccnl.level_by_code(level).base_salary.value_at(date(2026, 7, 1))


@pytest.mark.parametrize(
    ("promoted_on", "levels"),
    [(date(2026, 7, 1), ("4", "3")), (date(2026, 6, 30), ())],
    ids=["window-closed-before", "window-closing-on-the-day"],
)
def test_a_window_closed_before_the_promotion_is_paid_at_the_old_level(
    promoted_on: date, levels: tuple[str, ...]
) -> None:
    """Art. 221: the retribuzione in atto on 30 June; the open one at level 3.

    Promoted on 30 June, no window closed before it: none has a chain of its own.
    """
    ctx = _leaver(
        "commercio-confcommercio",
        "3",
        seniority=SeniorityFact(
            months=30,
            source=SenioritySource.EMPLOYER_RECORDS,
            as_of=date(2026, 7, 1),
            promotion=SeniorityPromotion(promoted_on, "4"),
        ),
        extra_month_settlements=(
            _window(date(2025, 7, 1), date(2026, 6, 30)),
            _window(date(2026, 7, 1), date(2027, 6, 30)),
        ),
    )
    assert [c.base for c in window_chains(ctx)] == [_base(code) for code in levels]


def test_without_a_promotion_or_an_average_every_window_takes_the_ratei_chain() -> None:
    """No chain of its own for any settlement."""
    assert window_chains(_leaver("commercio-confcommercio", "3")) == ()


def test_a_shift_worker_takes_the_average_premium_in_the_thirteenth() -> None:
    """Chimici, 3x7 cycle: 18% of the minimum of 2,250.76 is 405.14.

    The elemento perequativo is out of the base of the premium.
    """
    ctx = _leaver(
        "chimica-farmaceutica-federchimica", "D3", roles=frozenset({"turno_3x7"})
    )
    (chain,) = window_chains(ctx)
    assert [v for a, v in chain.allowances if a.code == "shift_average"] == [
        Decimal("405.14")
    ]


def test_a_producer_without_a_stated_fixed_part_takes_the_floor_too() -> None:
    """The floor is then read on the table of the month: 2,000 is over it."""
    ctx = _leaver(
        "vigilanza-privata-assiv",
        "4",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"produttore_esattore"}),
        commission=CommissionFacts(year_average=Decimal(2000)),
    )
    assert [c.base for c in window_chains(ctx)] == [Decimal(2000)] * len(
        ctx.settlements
    )


def test_the_deferred_averages_are_lines_that_say_what_they_average() -> None:
    """The two deferred elements of the ASSIV thirteenth, by their names."""
    ctx = _leaver(
        "vigilanza-privata-assiv",
        "4",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"gpg_night_road"}),
        thirteenth_presence_average=Decimal("87.30"),
        supplementary_average=Decimal(40),
    )
    assert [
        a.description
        for a, _ in window_chains(ctx)[0].allowances
        if a.code.endswith("average")
    ] == [
        "deferred supplementary work in extra months",
        "annual average of GPG night and risk allowances",
    ]
