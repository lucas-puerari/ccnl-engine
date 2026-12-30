"""2014 signed CCNL arts. 27, 29 bis, 33 and 34 bis, pp. 31-35.

'La traduzione ... delle relative maggiorazioni spettanti' and 'ulteriore
quantità ... pari al 4%': credit each hour at its actual paid band x 1.04.
The worker elects the bank by a signed agreement (banked=True).
"""

from __future__ import annotations

import json
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.serializers import (
    period_state_from_json,
    period_state_to_json,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import LeaveTakenEvent, OvertimeEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.working_time.inputs import OvertimeKind
from italian_payroll_engine.year.competence.services import calculate_competence_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.unit.italian_payroll_engine.builders import year_plan

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def _bank(level: str, subsector: str) -> None:
    employer = EmployerProfile(headcount=Headcount(20), subsector=subsector)

    def run(*events: OvertimeEvent) -> PeriodResult:
        return commercio_run(
            *events,
            month=1,
            employer=employer,
            ccnl_id="legno-lapidei-artigianato-confartigianato",
            level_code=level,
            category=WorkerCategory.OPERAIO,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        )

    ordinary = run()
    result = run(OvertimeEvent(date(2026, 1, 15), Decimal(8), banked=True))
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.accrued == Decimal("10.6496")
    assert result.period_gross == ordinary.period_gross


def test_wood_individual_bank() -> None:
    """Art. 33 p. 34: the wood D worker elects to rest 10.6496 hours."""
    _bank("D", "legno")


def test_stone_individual_bank() -> None:
    """Art. 34 bis p. 35: stone 5 also rests 10.6496 hours."""
    _bank("5", "lapidei")


def test_wood_weekday_41_to_44_bank_declared_default() -> None:
    """Arts. 27 p. 31 and 33 p. 34: 25% applies to weekly hours 41-44."""
    result = commercio_run(
        OvertimeEvent(
            date(2026, 1, 15),
            Decimal(4),
            kind=OvertimeKind.WEEKDAY,
            weekly_hours_before=Decimal(40),
            banked=True,
        ),
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.accrued == Decimal("5.20")  # 4 x 1.25 x 1.04
    assert ((Decimal("5.3248") - bank.accrued) * Decimal("1639.71") / 174).quantize(
        Decimal("0.01")
    ) == Decimal("1.18")


def test_stone_sixth_day_bank_declared_default() -> None:
    """Art. 29 bis pp. 32 and 34 bis p. 35: 28% first, 50% later."""
    result = commercio_run(
        OvertimeEvent(
            date(2026, 1, 17),
            Decimal(1),
            kind=OvertimeKind.SATURDAY,
            banked=True,
        ),
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="lapidei"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="5",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.accrued == Decimal("1.3312")
    assert ((Decimal("1.56") - bank.accrued) * Decimal("1628.71") / 174).quantize(
        Decimal("0.01")
    ) == Decimal("2.14")


def test_wood_weekday_tiers_credit_three_hours_on_each_side() -> None:
    """Art. 27: 41-44 are 25%, beyond 44 they are 28%."""
    result = commercio_run(
        OvertimeEvent(
            date(2026, 1, 15),
            Decimal(6),
            weekly_hours_before=Decimal(41),
            banked=True,
        ),
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.accrued == 3 * Decimal("1.30") + 3 * Decimal("1.3312")


def test_stone_sixth_day_tiers_credit_first_two_at_28_percent() -> None:
    """Art. 29 bis: first two sixth-day hours 28%, later hours 50%."""
    result = commercio_run(
        OvertimeEvent(
            date(2026, 1, 17), Decimal(5), kind=OvertimeKind.SATURDAY, banked=True
        ),
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="lapidei"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="5",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.accrued == 2 * Decimal("1.3312") + 3 * Decimal("1.56")


def test_wood_night_holiday_bank_sixty_percent() -> None:
    """Art. 29 p. 32: 'lavoro straordinario festivo notturno 60%'."""
    result = commercio_run(
        OvertimeEvent(
            date(2026, 1, 15),
            Decimal(1),
            kind=OvertimeKind.NIGHT_HOLIDAY,
            multiplier=Decimal("1.60"),
            banked=True,
        ),
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.accrued == Decimal("1.664")  # 1 x (1 + .60) x (1 + .04)
    assert (bank.accrued - Decimal("1.56")) * Decimal("1639.71") / 174 > Decimal("0.98")


@pytest.mark.parametrize(
    ("subsector", "level", "january", "february"),
    [("legno", "D", "83.25", "102.50"), ("lapidei", "5", "87.62", "107.89")],
)
def test_anniversaries_across_year_plans(
    subsector: str,
    level: str,
    january: str,
    february: str,
) -> None:
    """Jan and Feb each bank 8 x 1.28 x 1.04 = 10.6496 h; May rests 2 h.

    At wood D, 8.6496 + 10.6496 = 19.2992 h at 1674.71/174
    formerly paid 185.75 in Dec; now Dec 0, Jan 83.25 and Feb 102.50.
    At stone 5, 19.2992 h at 1762.71/174 formerly paid 195.51 in Dec;
    now Dec 0, Jan 87.62 and Feb 107.89 for the same two residuals.
    """
    agreement = "legno-lapidei-artigianato-confartigianato"
    employer = EmployerProfile(headcount=Headcount(20), subsector=subsector)
    employment = EmploymentPeriod(date(2026, 1, 1))
    prefix = "leave_banca_ore_"
    repo, resolver = bundled_repository(), bundled_policies()
    events: dict[int, tuple[WorkEvent, ...]] = {
        1: (OvertimeEvent(date(2026, 1, 15), Decimal(8), banked=True),),
        2: (OvertimeEvent(date(2026, 2, 15), Decimal(8), banked=True),),
        5: (LeaveTakenEvent(date(2026, 5, 15), LeaveBucket.BANCA_ORE, Decimal(2)),),
    }
    plan = year_plan(
        2026,
        agreement,
        level,
        employer=employer,
        category=WorkerCategory.OPERAIO,
        employment_period=employment,
        events=events,
    )
    first = calculate_competence_year(plan, repo=repo, resolver=resolver)
    assert all(not amounts(run, prefix) for run in first.period_results)
    carried = first.next_opening_state
    balances = [
        b for b in carried.accrual.leave.balances if b.bucket is LeaveBucket.BANCA_ORE
    ]
    assert [(b.accrual_month, b.residual) for b in balances] == [
        (1, Decimal("8.6496")),
        (2, Decimal("10.6496")),
    ]
    next_plan = year_plan(
        2027,
        agreement,
        level,
        employer=employer,
        category=WorkerCategory.OPERAIO,
        employment_period=employment,
        opening_state=carried,
    )
    jan, feb, mar = calculate_competence_year(
        next_plan, repo=repo, resolver=resolver, limit=3
    ).period_results
    assert [amounts(r, prefix) for r in (jan, feb, mar)] == [
        [Decimal(january)],
        [Decimal(february)],
        [],
    ]


def test_termination_before_the_anniversary() -> None:
    """8 x 1.28 x 1.04 x 1639.71/174 is EUR 100.36 at exit, before and after."""
    result = commercio_run(
        OvertimeEvent(date(2026, 1, 15), Decimal(8), banked=True),
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 1, 31)),
    )
    assert amounts(result, "leave_banca_ore_") == [Decimal("100.36")]
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.settled


def test_legacy_schema_30_bank_pays_in_december() -> None:
    """At (1674.71 + 14.296)/174, 13.312 h used to pay EUR 129.22.

    Now only the legacy 8 x 1.28 x 1.04 h pay EUR 103.38 in December.
    The new 2 x 1.28 x 1.04 h stay open until their anniversary.
    """

    def run(month: int, hours: int, opening: PeriodState | None = None) -> PeriodResult:
        return commercio_run(
            OvertimeEvent(date(2026, month, 15), Decimal(hours), banked=True),
            month=month,
            ccnl_id="legno-lapidei-artigianato-confartigianato",
            level_code="D",
            category=WorkerCategory.OPERAIO,
            employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
            employment_period=EmploymentPeriod(date(2024, 1, 1)),
            opening=opening,
        )

    january = run(1, 8)
    payload = json.loads(period_state_to_json(january.closing_state, envelope={}))
    assert payload["schema_version"] == 30
    accrual = payload["state"]["fields"]["accrual"]["fields"]
    for balance in accrual["leave"]["fields"]["balances"]["$tuple"]:
        del balance["fields"]["accrual_month"]
    saved = period_state_from_json(json.dumps(payload)).state
    december = run(12, 2, saved)
    assert amounts(december, "leave_banca_ore_") == [Decimal("103.38")]
    assert [
        (b.accrual_month, b.residual)
        for b in december.leave_balances
        if b.bucket is LeaveBucket.BANCA_ORE and not b.settled
    ] == [(12, Decimal("2.6624"))]
