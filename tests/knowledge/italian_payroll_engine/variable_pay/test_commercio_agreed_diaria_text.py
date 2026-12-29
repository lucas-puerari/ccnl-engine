"""Commercio, operatori di vendita: the diaria fissa of protocol art. 11.

2026 text, PDF p. 497: "La diaria fissa costituirà ad ogni effetto per il 50%
parte integrante della retribuzione", which the norma di interpretazione
autentica (PDF p. 498) limits to "l'incidenza di tale elemento nel calcolo
della retribuzione degli istituti riflessi", the tax and INPS bases staying
those of the law; "per i giorni di mancato viaggio", letter a), "una
indennità nella misura di 2/5 della diaria".

By hand, OV1 in 2026.  Ten days outside the comune at 60: 600 paid, 46.48 x 10
= 464.80 exempt (art. 51 c. 5 TUIR), 135.20 taxable as without the clause, 300
in the TFR base (not 300 + 135.20).  With meals and lodging given the
exemption is 15.49 a day: 445.10 taxable, more than the half, so 445.10 enters
the base (art. 253, which protocol art. 20 leaves as it is); within the comune
nothing is exempt and the whole 600 enters.  Twelve days not travelled at 60: 2/5 is
24, 288 paid, taxable and in the TFR base.  An average diaria of 1,000 a
month: 500 is pay, so a whole tredicesima or quattordicesima grows by 500,
three days of ferie by 3 x 500 / 26 = 57.69, and the residual leave and the
notice read a monthly pay 500 higher.
"""

from __future__ import annotations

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
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import (
    LeaveTakenEvent,
    NoticeIndemnityEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import CommissionFacts, EmploymentPeriod, Permanent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("commercio-confcommercio")

_ENGINE = PayrollEngine.bundled()
_MARCH = PayrollRun.regular(year=2026, month=3)
_DAY = date(2026, 3, 9)


def _run(
    run: PayrollRun,
    *events: WorkEvent,
    average: Decimal | None = None,
    period: EmploymentPeriod | None = None,
) -> PeriodResult:
    return _ENGINE.calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="OV1",
                seniority=new_hire(2026),
                contract_type=Permanent(),
                employment_period=period,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=events,
                commission=CommissionFacts(twelve_month_average=Decimal(0)),
                agreed_diaria_average=average,
            ),
        )
    )


def _entries(result: PeriodResult, account: AccountKind) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account is account), Decimal(0)
    )


def _travel(**changes: object) -> TravelAllowanceEvent:
    fields: dict[str, object] = {
        "event_date": _DAY,
        "days": 10,
        "outside_municipality": True,
        "meals_lodging": "none",
        "daily_amount": Decimal(60),
        **changes,
    }
    return TravelAllowanceEvent(**fields)  # type: ignore[arg-type]


def _decision(result: PeriodResult) -> dict[str, object]:
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "travel_allowance"
        and d.reason_code != "caller_supplied_amount"
    )
    return {**decision.inputs, "taxable": decision.amount}


def _paid(result: PeriodResult, kind: str) -> Decimal:
    return sum((i.amount for i in result.pay_items if i.kind == kind), Decimal(0))


def test_half_of_the_diaria_enters_the_tfr_base() -> None:
    """600 paid, 135.20 taxable; 300 more in the TFR base, 300 / 13.5 = 22.22."""
    halved = _run(_MARCH, _travel())
    left_out = _run(_MARCH, _travel(tfr_base="none"))
    decision = _decision(halved)

    assert decision["tfr_base"] == "agreed_share"
    assert decision["taxable"] == Decimal("135.20")
    accrued = _paid(halved, "tfr_accrual_item") - _paid(left_out, "tfr_accrual_item")
    assert accrued == Decimal("22.22")


@pytest.mark.parametrize(
    ("changes", "accrued"),
    [
        ({"meals_lodging": "both"}, "32.97"),
        ({"outside_municipality": False}, "44.44"),
    ],
    ids=["meals-and-lodging", "within-the-comune"],
)
def test_a_larger_taxable_part_enters_the_tfr_base(
    changes: dict[str, object], accrued: str
) -> None:
    """445.10 / 13.5 = 32.97 and 600 / 13.5 = 44.44 of TFR."""
    result = _run(_MARCH, _travel(**changes))
    left_out = _run(_MARCH, _travel(**changes, tfr_base="none"))

    difference = _paid(result, "tfr_accrual_item") - _paid(left_out, "tfr_accrual_item")
    assert difference == Decimal(accrued)


def test_the_tax_and_inps_bases_stay_those_of_the_law() -> None:
    """The clause moves the TFR alone: contributions and tax as with none."""
    clause = _run(_MARCH, _travel())
    law = _run(_MARCH, _travel(tfr_base="none"))

    assert clause.contribution_breakdown == law.contribution_breakdown
    assert clause.tax_computation == law.tax_computation
    assert clause.period_net == law.period_net


def test_a_day_not_travelled_is_paid_two_fifths() -> None:
    """Twelve days at 60 x 2/5 = 24: 288, taxable in full."""
    idle = _travel(days=12, outside_municipality=False, not_travelled=True)
    result = _run(_MARCH, idle)
    decision = _decision(result)

    paid = _entries(result, AccountKind.CASH_EARNINGS) - _entries(
        _run(_MARCH), AccountKind.CASH_EARNINGS
    )
    assert paid == Decimal("288.00")
    assert decision["taxable"] == Decimal("288.00")
    assert decision["exempt_amount"] == Decimal(0)
    assert decision["tfr_base"] == "above_exempt"


@pytest.mark.parametrize(
    "run",
    [PayrollRun.thirteenth(2026, 12), PayrollRun.fourteenth(2026, 6)],
    ids=["tredicesima", "quattordicesima"],
)
def test_an_extra_month_holds_half_of_the_average(run: PayrollRun) -> None:
    """A whole extra month grows by 500."""
    with_diaria = _run(run, average=Decimal(1000)).period_gross
    without = _run(run, average=Decimal(0)).period_gross

    assert with_diaria - without == Decimal(500)


def test_a_day_of_ferie_holds_a_26th_of_the_half() -> None:
    """Three days of ferie: 57.69; a month without ferie pays none of it."""
    ferie = LeaveTakenEvent(_DAY, LeaveBucket.FERIE, Decimal(3))
    with_diaria = _run(_MARCH, ferie, average=Decimal(1000)).period_gross

    assert with_diaria - _run(_MARCH, ferie).period_gross == Decimal("57.69")
    assert _run(_MARCH, average=Decimal(1000)).period_gross == _run(_MARCH).period_gross


def test_the_payments_of_the_termination_read_the_half() -> None:
    """Dismissed on 31 March without notice after three months.

    The residual leave reads a monthly pay 500 higher; the ratei of the two
    extra months grow by 2 x 500 x 3 / 12 = 250; the notice of art. 19 (30
    days) is a month of art. 2121 c.c., (1,187.00 + 530.04 + 500) x 14 / 12 =
    2,586.55, 2,003.21 without the diaria.
    """
    period = EmploymentPeriod(
        date(2026, 1, 1),
        date(2026, 3, 31),
        TerminationCause.DISMISSAL,
        just_cause=False,
    )
    act = NoticeIndemnityEvent(date(2026, 3, 31))
    stated = _run(_MARCH, act, average=Decimal(1000), period=period)
    none = _run(_MARCH, act, average=Decimal(0), period=period)

    leave = [
        next(
            d.inputs["monthly_pay"]
            for d in result.decisions
            if d.capability == "termination_residual_leave"
        )
        for result in (stated, none)
    ]
    assert leave == [Decimal("2217.04"), Decimal("1717.04")]
    assert _paid(stated, "extra_month_earning") - _paid(
        none, "extra_month_earning"
    ) == Decimal(250)
    assert _paid(stated, "notice_indemnity_item") == Decimal("2586.55")
    assert _paid(none, "notice_indemnity_item") == Decimal("2003.21")
