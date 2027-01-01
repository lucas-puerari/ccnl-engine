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


def _leaver(
    ccnl_id: str, level: str, *, hired: date = date(2024, 1, 1), **facts: object
) -> RunContext:
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=7),
        payment_date=date(2026, 7, 27),
        ccnl_id=ccnl_id,
        level_code=level,
        opening_state=PeriodState.zero(),
        employment_period=EmploymentPeriod(hired, date(2026, 7, 31)),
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


_DEFERRED_THIRTEENTH = (
    ExtraMonthAccrual(
        kind=ExtraMonthKind.THIRTEENTH,
        window=AccrualWindow(date(2025, 1, 1), date(2025, 1, 1), date(2025, 12, 31)),
        months=12,
    ),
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


@pytest.mark.parametrize(
    "seniority",
    [None, SeniorityFact(30, date(2026, 7, 1), SenioritySource.EMPLOYER_RECORDS)],
    ids=["no-seniority", "seniority-without-promotion"],
)
def test_without_a_promotion_or_an_average_every_window_takes_the_ratei_chain(
    seniority: SeniorityFact | None,
) -> None:
    """Stating seniority without a promotion does not give any window its own pay."""
    ctx = _leaver("commercio-confcommercio", "3", seniority=seniority)

    assert window_chains(ctx) == ()


def test_the_old_level_keeps_the_workers_category_for_seniority() -> None:
    """Postal services art. 35: a level 3 operaio has one step of EUR 49.70."""
    ctx = _leaver(
        "servizi-postali-appalto-fise",
        "2",
        category=WorkerCategory.OPERAIO,
        hired=date(2021, 7, 1),
        seniority=SeniorityFact(
            months=60,
            source=SenioritySource.EMPLOYER_RECORDS,
            as_of=date(2026, 7, 1),
            promotion=SeniorityPromotion(date(2026, 7, 1), "3"),
        ),
        extra_month_settlements=_DEFERRED_THIRTEENTH,
    )
    (chain,) = window_chains(ctx)

    assert chain.seniority == Decimal("49.70")


def test_the_closed_window_uses_the_old_levels_seniority_start_date() -> None:
    """Portieri art. 129: A6 counts from December 2003, not the 2000 hire.

    Just over 22 eligible years yield seven three-year steps at EUR 10 each.
    """
    hired = date(2000, 1, 1)
    ctx = _leaver(
        "portieri-fabbricati-confedilizia",
        "A3",
        hired=hired,
        seniority=SeniorityFact(
            months=0,
            source=SenioritySource.EMPLOYER_RECORDS,
            as_of=hired,
            promotion=SeniorityPromotion(date(2026, 7, 1), "A6"),
        ),
        extra_month_settlements=_DEFERRED_THIRTEENTH,
    )
    (chain,) = window_chains(ctx)

    assert chain.seniority == 7 * Decimal(10)


def test_a_closed_window_keeps_the_earlier_promotion_for_seniority() -> None:
    """ABI art. 94: QD3 starts its clock in January 2021, not at the hire.

    On the old grade there is one step, after 48 months; the second needs 84.
    """
    hired = date(2017, 1, 1)
    ctx = _leaver(
        "bancari-abi",
        "QD4",
        hired=hired,
        seniority=SeniorityFact(
            months=0,
            source=SenioritySource.EMPLOYER_RECORDS,
            as_of=hired,
            promotion=SeniorityPromotion(
                date(2026, 7, 1),
                "QD3",
                earlier=SeniorityPromotion(date(2021, 1, 1), "QD2"),
            ),
        ),
        extra_month_settlements=_DEFERRED_THIRTEENTH,
    )
    (chain,) = window_chains(ctx)

    assert chain.seniority == Decimal("109.61")


@pytest.mark.parametrize(
    ("ccnl", "level", "stated_average", "code", "expected"),
    [
        (
            "chimica-farmaceutica-federchimica",
            "D3",
            None,
            "shift_average",
            Decimal("405.14"),
        ),
        (
            "informatica-pmi-unimatica",
            "5",
            Decimal(100),
            "shift_premium_average",
            Decimal(100),
        ),
    ],
    ids=["premium-from-shift-cycle", "stated-average"],
)
def test_a_shift_worker_takes_the_average_premium_in_the_thirteenth(
    ccnl: str, level: str, stated_average: Decimal | None, code: str, expected: Decimal
) -> None:
    """Chimici 3x7: 18% of 2,250.76 is 405.14; Unimatica uses the stated average.

    The elemento perequativo is out of the base of the premium.
    """
    ctx = _leaver(
        ccnl,
        level,
        roles=frozenset({"turno_3x7"}) if stated_average is None else None,
        shift_premium_average=stated_average,
    )
    (chain,) = window_chains(ctx)

    assert [v for a, v in chain.allowances if a.code == code] == [expected]


def test_each_extra_month_takes_commissions_from_its_own_window() -> None:
    """Commercio arts. 224-225: current year for the 13th; 12 months for the 14th."""
    ctx = _leaver(
        "commercio-confcommercio",
        "3",
        commission=CommissionFacts(
            year_average=Decimal(80), twelve_month_average=Decimal(120)
        ),
    )
    commissions = {
        s.kind: [v for a, v in chain.allowances if a.code == "commission_average"]
        for s, chain in zip(ctx.settlements, window_chains(ctx), strict=True)
    }

    assert commissions == {
        ExtraMonthKind.THIRTEENTH: [Decimal(80)],
        ExtraMonthKind.FOURTEENTH: [Decimal(120)],
    }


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
