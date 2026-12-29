"""G24 c. 4: the daily allowance also on the days of ferie, from 1 July 2025.

Hand oracle, January 2026, rotating shift at an airport over 20 km: 17
presence days and 3 working days of ferie.  G24 (17 + 3) x 5.73 = 114.60;
G25 and G26 only on presence, 17 x 0.26 = 4.42 each.  Without the presence
count, the ferie alone: 3 x 5.73 = 17.19.  Before 1 July 2025 the ferie add
nothing: 17 x 2.73 = 46.41.
"""

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.presence.rules import (
    add_daily_presence,
    ferie_day_rate,
)
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, WorkerCategory
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.results import PeriodResult
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_ENGINE = PayrollEngine.bundled()
_ROLES = frozenset({"rotating_shift_h16_h24", "airport_over_20km"})


def _run(days: int | None) -> PeriodResult:
    ferie = LeaveTakenEvent(date(2026, 1, 12), LeaveBucket.FERIE, Decimal(3))
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=1),
            payment_date=date(2026, 1, 27),
            employment=Employment(
                ccnl_id="trasporto-aereo-assaeroporti",
                level_code="9",
                category=WorkerCategory.OPERAIO,
                seniority=new_hire(),
                roles=_ROLES,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2026, 1, 1)),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                presence_days=days,
                site_presence_days=days,
                regione="IT-25",
                comune_belfiore="A005",
                events=(ferie,),
            ),
        )
    )


def _daily(result: PeriodResult, code: str) -> list[Decimal]:
    return [item.amount for item in result.pay_items if code in item.item_id]


def test_the_ferie_days_pay_g24_only() -> None:
    """G24 on 20 days, G25 and G26 on the 17 of presence."""
    result = _run(17)
    assert _daily(result, "G24_SHIFT_DAILY") == [Decimal("114.60")]
    assert _daily(result, "G25_SHIFT_DAILY") == [Decimal("4.42")]
    assert _daily(result, "G26_FAR_DAILY") == [Decimal("4.42")]


def test_the_ferie_pay_without_the_presence_count() -> None:
    """Unknown presence: the ferie alone, the count still asked."""
    result = _run(None)
    assert _daily(result, "G24_SHIFT_DAILY") == [Decimal("17.19")]
    assert not _daily(result, "G25_SHIFT_DAILY")
    assert any("presence_days" in b.detail for b in result.blockers)


def test_no_ferie_share_before_july_2025() -> None:
    """June 2025: 17 x 2.73 = 46.41, the 3 days of ferie add nothing."""
    rules = load_ccnl("trasporto-aereo-assaeroporti").parameters
    chain = MonthlyPayChain(Decimal(1000), Decimal(0), ())
    june = add_daily_presence(
        chain,
        rules.daily_presence_allowances,
        date(2025, 6, 1),
        frozenset({"rotating_shift_h16_h24"}),
        17,
        None,
        Decimal(3),
    )
    paid = {a.code: v for a, v in june.allowances}
    assert paid["G24_SHIFT_DAILY"] == Decimal("46.41")
    july = add_daily_presence(
        chain,
        rules.daily_presence_allowances,
        date(2025, 7, 1),
        frozenset({"rotating_shift_h16_h24"}),
        None,
        None,
        Decimal(0),
    )
    assert "G24_SHIFT_DAILY" not in {a.code for a, _ in july.allowances}


def test_the_ferie_day_rate_of_the_settlement() -> None:
    """From July 2025: 5.73 on rotating shifts, 6.97 otherwise; before, none."""
    rules = load_ccnl("trasporto-aereo-assaeroporti").parameters
    allowances = rules.daily_presence_allowances
    shift = frozenset({"rotating_shift_h16_h24", "airport_over_20km"})
    assert ferie_day_rate(allowances, date(2025, 6, 1), shift) == Decimal(0)
    assert ferie_day_rate(allowances, date(2025, 7, 1), shift) == Decimal("5.73")
    assert ferie_day_rate(allowances, date(2026, 1, 1), frozenset()) == Decimal("6.97")
