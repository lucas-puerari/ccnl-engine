"""The Cassa Edile accrual of a month of sickness or injury without work.

Allegato B (artigianato) and C (cooperative), point 4: in a pay period
without any hour worked the conventional net does not apply, "le imposte ed
i contributi effettivi sugli accantonamenti sono detratti dall'impresa dagli
accantonamenti stessi".  The accrual is the 18.5% less its pro rata share
of the employee contributions of the run (over their base) and of the IRPEF
of the period (over its taxable income).

January 2026, level 3 operaio hired in 2020, no hour worked: 20 working
days Monday to Friday without 1 and 6 January, 160 hours.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.balance.cash.account.models import WithholdingShortfall
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.hourly.absence.handlers import (
    ACCRUED_ON_ABSENCE,
)
from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.legal_scenario

_CNA = "edilizia-artigianato-cna"
_ANCPL = "edilizia-cooperative-ancpl"
_ANIEM = "edilizia-pmi-confapi-aniem"
_PREFIX = "2026-01-regular_evt0_"


def _january(
    ccnl: str,
    event: WorkEvent,
    hours: Decimal = Decimal(0),
    month: int = 1,
    opening: PeriodState | None = None,
) -> PeriodResult:
    employment = Employment(
        ccnl_id=ccnl,
        level_code="3",
        category=WorkerCategory.OPERAIO,
        seniority=SeniorityFact.since(
            date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        roles=frozenset(),
        tfr_treasury_fund=False,
    )
    return regular_period(
        employment=employment,
        month=month,
        opening_state=opening,
        current_year=employment_only(),
        ordinary_hours_worked=ContributableHours(hours),
        events=(event,),
        employer=EmployerProfile(
            provincial_pay_element=False, headcount=Headcount(10), cigs_indotto=False
        ),
    )


def _sick_month() -> SicknessEpisode:
    return SicknessEpisode(
        episode_id="e1",
        started_on=date(2026, 1, 1),
        ended_on=date(2026, 1, 31),
        inps_base=InpsSicknessBase(Decimal(2000), Decimal(0), paid_days=26),
    )


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.removeprefix(_PREFIX): i.amount
        for i in result.pay_items
        if i.item_id.startswith(_PREFIX)
    }


def _withheld(result: PeriodResult, item: str) -> Decimal:
    (entry,) = [
        e
        for e in result.ledger_entries
        if e.source_item_id == f"{_PREFIX}{item}"
        and e.account is AccountKind.BILATERAL_FUND_EMPLOYEE
    ]
    return entry.amount


def _accrual_decisions(result: PeriodResult) -> list[dict[str, Decimal | str]]:
    return [
        dict(d.inputs)
        for d in result.decisions
        if d.reason_code == ACCRUED_ON_ABSENCE and "accrual" in d.inputs
    ]


@pytest.mark.parametrize(
    ("ccnl", "gross", "contributions", "irpef", "accrual", "net"),
    [
        (_CNA, "332.71", "30.58", "26.82", "275.31", "1455.99"),
        (_ANCPL, "325.32", "29.90", "25.11", "270.31", "1450.14"),
        pytest.param(
            _ANIEM,
            "330.97",
            "30.42",
            "26.41",
            "274.14",
            "1454.60",
            marks=pytest.mark.census("edilizia-pmi-confapi-aniem"),
        ),
    ],
    ids=["cna", "ancpl", "aniem"],
)
def test_a_sick_month_accrues_the_gross_less_its_real_withholdings(
    ccnl: str, gross: str, contributions: str, irpef: str, accrual: str, net: str
) -> None:
    """160 hours of sickness, the 18.5% of the hourly base.

    CNA: 160 x 11.240289 = 1,798.45, 18.5% = 332.71.  INPS base 976.96
    (integration 486.96, carenza 157.29, the 332.71; the INPS indemnity of
    1,012.77 is not contributory), 977 in whole euro; employee
    contributions 89.79, no FSBA for a building firm: 332.71 x 89.79 / 977
    = 30.58.  Taxable 1,989.73 - 89.79 = 1,899.94, IRPEF of the period 168.64:
    (332.71 - 30.58) x 168.64 / 1,899.94 = 26.82.  Accrual 332.71 - 30.58
    - 26.82 = 275.31, not the conventional 1,798.45 x 14.2% = 255.38.  Net
    1,989.73 - 89.79 - 168.64 - 275.31 = 1,455.99.

    ANCPL: 160 hours at the hourly base of January, 1,758.47, 18.5% =
    325.32; base 955, employee contributions 87.76 at 9.19%:
    325.32 x 87.76 / 955 = 29.90; taxable 1,968.03 - 87.76 = 1,880.27,
    IRPEF 159.82: 295.42 x 159.82 / 1,880.27 = 25.11; accrual 270.31.

    ANIEM (Allegato E, PDF p. 194): 160 hours at 1,934.38 / 173 = 1,789.02,
    18.5% = 330.97; base 972, employee contributions 89.33: 330.97 x 89.33 /
    972 = 30.42; taxable 1,984.62 - 89.33 = 1,895.29, IRPEF 166.55: 300.55 x
    166.55 / 1,895.29 = 26.41; accrual 274.14.
    """
    result = _january(ccnl, _sick_month())
    items = _items(result)

    assert items["cassa_edile_sickness0"] == Decimal(gross)
    assert items["cassa_edile_sickness0_accrual"] == Decimal(accrual)
    assert _withheld(result, "cassa_edile_sickness0_accrual") == Decimal(accrual)
    assert result.period_net == Decimal(net)
    (decision,) = _accrual_decisions(result)
    assert decision["withholdings"] == "real"
    assert decision["employee_contributions"] == Decimal(contributions)
    assert decision["irpef"] == Decimal(irpef)
    assert decision["accrual"] == Decimal(accrual)
    assert "net_rate" not in decision
    assert "cassa_edile_net_without_work" not in {x.id for x in result.limitations}


@pytest.mark.census("edilizia-artigianato-cna")
def test_the_worker_keeps_what_the_accrual_does_not_bear() -> None:
    """Net and accrual together are the gross less contributions and IRPEF."""
    result = _january(_CNA, _sick_month())
    items = _items(result)

    assert result.period_net + items["cassa_edile_sickness0_accrual"] == (
        result.period_gross
        - result.contribution_breakdown.employee
        - result.tax_computation.ordinary_tax
    )


def test_injury_bands_each_bear_their_share() -> None:
    """Injury from Thursday 1 January to the 31st, CNA.

    Band 0 (days 0-3, Friday 2 only a working day): 8 hours, 89.92, 18.5%
    = 16.64.  Band 1 (days 4-30): 19 days, 152 hours, 1,708.52, 7.4% =
    126.43.  INPS base 200 (199.99), employee 18.38:
    16.64 x 18.38 / 200 = 1.53 and 126.43 x 18.38 / 200 = 11.62.  No IRPEF
    on the taxable of the month: accruals 15.11 and 114.81.  The 2.97%
    riposi of the carenza days stay in cash, without an accrual.
    """
    result = _january(_CNA, WorkInjuryEvent(date(2026, 1, 1), date(2026, 1, 31)))
    items = _items(result)

    assert items["cassa_edile_injury0_accrual"] == Decimal("15.11")
    assert items["cassa_edile_injury1_accrual"] == Decimal("114.81")
    assert items["riposi_annui_injury1"] == Decimal("2.67")
    assert "riposi_annui_injury1_accrual" not in items
    assert [d["employee_contributions"] for d in _accrual_decisions(result)] == [
        Decimal("1.53"),
        Decimal("11.62"),
    ]


def test_a_month_with_hours_worked_keeps_the_conventional_net() -> None:
    """Eight hours worked: the 14.2% of the 1,708.52 of 19 sick days."""
    episode = SicknessEpisode(
        episode_id="e1",
        started_on=date(2026, 1, 5),
        ended_on=date(2026, 1, 31),
        inps_base=InpsSicknessBase(Decimal(2000), Decimal(0), paid_days=26),
    )
    result = _january(_CNA, episode, hours=Decimal(8))
    items = _items(result)
    (decision,) = [
        dict(d.inputs)
        for d in result.decisions
        if d.reason_code == ACCRUED_ON_ABSENCE and "net_rate" in d.inputs
    ]

    assert items["cassa_edile_sickness0_accrual"] == Decimal("242.61")
    assert decision["accrual"] == Decimal("242.61")
    assert "withholdings" not in decision


def test_a_sick_february_of_a_worker_paid_by_the_hour_has_no_quota_mismatch() -> None:
    """No monthly pay is posted for the 160 hours of the sick days to deduct."""
    episode = SicknessEpisode(
        episode_id="e1",
        started_on=date(2026, 2, 1),
        ended_on=date(2026, 2, 28),
        inps_base=InpsSicknessBase(Decimal(2000), Decimal(0), paid_days=26),
    )
    result = _january(_CNA, episode, month=2)

    assert "sickness_month_quota_mismatch" not in {i.code for i in result.issues}


def test_irpef_carried_in_unwithheld_is_not_a_tax_on_the_accrual() -> None:
    """50 of IRPEF an earlier run left: the accrual still bears 26.82."""
    zero = PeriodState.zero()
    opening = replace(
        zero, cash=replace(zero.cash, shortfall=WithholdingShortfall(irpef=Decimal(50)))
    )
    result = _january(_CNA, _sick_month(), opening=opening)
    (decision,) = _accrual_decisions(result)

    assert result.tax_computation.ordinary_tax == Decimal("218.64")
    assert decision["irpef"] == Decimal("26.82")
