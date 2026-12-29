"""The reading a run names when it withholds the notice of a housed worker.

Lavoro domestico art. 40: c. 1 halves "i suddetti termini" on a resignation,
c. 3 sets 30 and 60 days for a worker with a dwelling of the employer.  Level
BS live-in with board and lodging: 1253.19 x 13 / 12 = 1357.62 a month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LodgingHeating,
    SeniorityFact,
    SenioritySource,
    ServiceLodging,
    TerminationCause,
)
from italian_payroll_engine.termination.notice.protection.rules import (
    halved_housed_notice,
)
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue

_CCNL = "lavoro-domestico-convivente"
_HIRED = date(2025, 1, 1)
_ACT = date(2026, 3, 1)
_CODE = "notice_housed_resignation_reading"


def _resigned(
    ended: date, *, housed: bool = True, withheld: bool = True
) -> tuple[list[Decimal | None], list[CalculationIssue]]:
    """Return the notice decided and the reading named, if any.

    Returns:
        The amounts of the notice decisions and the issues of the reading.
    """
    result = domestic_month(
        _CCNL,
        "BS",
        3,
        NoticeIndemnityEvent(_ACT, withheld_from_worker=withheld),
        period=EmploymentPeriod(
            _HIRED, ended, TerminationCause.RESIGNATION, just_cause=False
        ),
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        roles=frozenset(),
        lodging=ServiceLodging(LodgingHeating.CENTRAL) if housed else None,
    )
    amounts = [
        d.amount
        for d in result.decisions
        if d.capability == "termination_notice" and d.reason_code.startswith("notice_")
    ]
    return amounts, [i for i in result.issues if i.code == _CODE]


@pytest.mark.parametrize(
    ("ended", "whole", "halved"),
    [(1, "2715.25", "1357.62"), (11, "2262.70", "905.08"), (31, "1357.62", "0.00")],
)
def test_the_run_names_the_halved_notice(ended: int, whole: str, halved: str) -> None:
    """60 days or 30; ten days worked leave 50 or 20, thirty leave 30 or none."""
    amounts, issues = _resigned(date(2026, 3, ended))
    (issue,) = issues

    assert amounts == [Decimal(whole)]
    assert issue.message == (
        f"{whole} is withheld for the whole notice of a worker with a dwelling "
        "of the employer who resigns: the CCNL does not say whether the halving "
        "of the other resignations reaches this notice; halved, the worker "
        f"would owe {halved}"
    )
    assert issue.capability == "termination_notice"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.RULE
    assert issue.blocks is False


def test_nothing_is_named_without_a_withholding_or_a_dwelling() -> None:
    """7 days by c. 1, 316.78; a debt not withheld costs the worker nothing."""
    assert _resigned(_ACT, housed=False) == ([Decimal("316.78")], [])
    assert _resigned(_ACT, withheld=False) == ([Decimal(0)], [])


def test_the_halved_notice_keeps_the_rest_of_the_rules() -> None:
    """15 and 30 days in place of 30 and 60, for the bands of a dwelling alone."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.notice is not None
    rules = work.notice

    assert halved_housed_notice(rules) is None
    housed = rules.model_copy(update={"bands": rules.housed_bands})
    halved = halved_housed_notice(housed)
    assert halved is not None
    assert [b.days for b in halved.bands] == [15, 30]
    assert [b.up_to_months for b in halved.bands] == [12, None]
    assert halved.provenance == rules.provenance
