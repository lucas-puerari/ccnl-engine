"""Chapter VIII, signed 2022 PDF p. 172, silk finishing specialists.

A level 3 worker in March 2026 has EUR 1,853.17 monthly pay. The named
occupation receives normal net pay on sick days 1-180 after the insurer's
indemnity. Three waiting days have no INPS indemnity, so the employer owes
6 x 1,853.17 / 26 = EUR 427.65 for two short illnesses.
For an injury of 4 March, the first three waiting days likewise cost
EUR 213.83. The INAIL indemnity on six further days is EUR 278.51 and
is set against the net pay, not added to a second full wage.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.absence.insured.injury.integration.rules import tops_up
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def specialist() -> Employment:
    """Build the worker with the specialist occupation independent of the level.

    Returns:
        The worker with the occupation stated in Employment.roles.
    """
    return Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        roles=frozenset({"silk_finishing_superspecialist"}),
        seniority=new_hire(2026),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )


def test_specialist_sickness_waiting_days() -> None:
    """The specialist gets full pay on the second short episode too."""
    result = regular_period(
        employment=specialist(),
        year=2026,
        month=3,
        events=(
            SicknessEpisode("first", date(2026, 3, 2), date(2026, 3, 4)),
            SicknessEpisode("second", date(2026, 3, 9), date(2026, 3, 11)),
        ),
    )
    assert sum(
        (i.amount for i in result.pay_items if i.item_id.endswith("_crnz")),
        Decimal(0),
    ) == Decimal("427.65")


def test_specialist_sickness_continues_after_day_180() -> None:
    """The half-rate after day 180 is allocated per day.

    2022 p. 172 gives full net pay through day 180; renewal p. 20
    gives 50% thereafter. Eight days x 1853.17 / 26 x 50% = 285.10
    rounded at the end; the engine rounds daily shares before summing
    and allocates EUR 285.11 to the eight March days.
    """
    worker = replace(
        specialist(),
        seniority=SeniorityFact.since(
            date(2025, 1, 1), SenioritySource.EMPLOYMENT_CONTRACT
        ),
    )
    result = regular_period(
        employment=worker,
        year=2026,
        month=3,
        events=(SicknessEpisode("long", date(2025, 9, 1), date(2026, 3, 10)),),
    )
    # Point 10, T 172/R 20: eight March sick days after day 180 have
    # EUR 1853.17 / 26 * 8 * 50% = EUR 285.10 before daily rounding;
    # eight rounded daily shares give EUR 285.11 (formerly EUR 0).
    assert [i.amount for i in result.pay_items if i.item_id.endswith("_intg")] == [
        Decimal("285.11")
    ]


def test_specialist_injury_top_up_after_day_180() -> None:
    """The art. 61 target continues through clinical recovery."""
    worker = replace(
        specialist(),
        seniority=SeniorityFact.since(
            date(2025, 1, 1), SenioritySource.EMPLOYMENT_CONTRACT
        ),
    )
    injury = WorkInjuryEvent(date(2025, 9, 1), date(2026, 3, 10))
    february = regular_period(employment=worker, year=2026, month=2, events=(injury,))
    march = regular_period(employment=worker, year=2026, month=3, events=(injury,))
    assert [i for i in february.pay_items if i.item_id.endswith("_intg")]
    assert [i for i in march.pay_items if i.item_id.endswith("_inail")]
    work_rules = load_ccnl("tessile-smi").work_rules
    assert work_rules is not None
    rule = work_rules.injury_rules_by_role["silk_finishing_superspecialist"]
    assert tops_up(rule, injury.injury_on, date(2026, 2, 27))
    assert tops_up(rule, injury.injury_on, date(2026, 2, 28))
    # Point 10, T 172 and T 77: art. 61 still targets 100% net beyond
    # 180 days; here the INAIL payment of EUR 580.23 already covers the
    # amount due for the remaining paid days, so employer top-up is EUR 0.
    assert not [i for i in march.pay_items if i.item_id.endswith("_intg")]


def test_specialist_injury_net_top_up() -> None:
    """Three waiting days are the same as the first three sick days."""
    result = regular_period(
        employment=specialist(),
        year=2026,
        month=3,
        events=(WorkInjuryEvent(date(2026, 3, 4), date(2026, 3, 13)),),
    )
    assert [i.amount for i in result.pay_items if i.item_id.endswith("_crnz")] == [
        Decimal("213.83")
    ]
    assert [i.amount for i in result.pay_items if i.item_id.endswith("_inail")] == [
        Decimal("278.51")
    ]
