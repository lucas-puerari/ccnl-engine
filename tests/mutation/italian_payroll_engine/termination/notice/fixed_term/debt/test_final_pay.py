"""The run of a worker who ends a fixed term early, or is dismissed for a fault.

Turismo arts. 211 and 262 cc. 2-3: level 4, hired on 1 June 2026 to 30
September, gone on 15 August, owes 1,695.69 x 14 / 12 x 1.5 = 2,967.46.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiCase,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_LAST = date(2026, 8, 15)
_GONE = TerminationCause.RESIGNATION
_SENT = TerminationCause.DISMISSAL
_ASKS_CAUSE = "fixed_term_end_just_cause_unknown"
_ASKS_FAULT = "fixed_term_end_fault_unstated"
_ASKS_DEBT = "fixed_term_end_owed_by_worker"


def _end(
    cause: TerminationCause,
    just_cause: bool | None,
    disciplinary: bool | None = None,
    *,
    withheld: bool | None = None,
    naspi: NaspiCase | None = None,
) -> PeriodResult:
    return run(
        "regular",
        8,
        period=EmploymentPeriod(
            date(2026, 6, 1),
            _LAST,
            cause,
            just_cause=just_cause,
            disciplinary_dismissal=disciplinary,
            naspi_case=naspi,
        ),
        employment={"contract_type": FixedTerm(term_ends_on=date(2026, 9, 30))},
        events=(NoticeIndemnityEvent(_LAST, withheld_from_worker=withheld),),
    )


@pytest.mark.parametrize(
    ("cause", "just_cause", "disciplinary", "withheld", "codes", "posted"),
    [
        (_GONE, False, None, True, set(), True),
        (_GONE, False, None, None, {_ASKS_DEBT}, False),
        (_GONE, False, None, False, set(), False),
        (_GONE, None, None, True, {_ASKS_CAUSE}, False),
        (_GONE, True, None, True, set(), False),
        (_SENT, True, True, True, set(), True),
        (_SENT, True, False, True, set(), False),
        (_SENT, True, None, True, {_ASKS_FAULT}, False),
        (_SENT, None, None, True, {_ASKS_CAUSE}, False),
    ],
)
def test_the_debt_and_the_facts_it_asks(
    cause: TerminationCause,
    just_cause: bool | None,
    disciplinary: bool | None,
    withheld: bool | None,
    codes: set[str],
    posted: bool,
) -> None:
    """Withheld only when stated; each missing fact has its own issue."""
    result = _end(cause, just_cause, disciplinary, withheld=withheld)
    asked = {i.code for i in result.issues} & {_ASKS_CAUSE, _ASKS_FAULT, _ASKS_DEBT}
    assert asked == codes
    lines = [i.item_id for i in result.pay_items if "notice_worker_debt" in i.item_id]
    assert bool(lines) == posted


def test_a_dismissal_without_a_reason_still_pays_the_worker() -> None:
    """Art. 211 c. 1: the same sum, owed by the employer."""
    result = _end(_SENT, just_cause=False)
    paid = [i.amount for i in result.pay_items if "_evt0" in i.item_id]
    assert [str(amount) for amount in paid] == ["2967.46"]


def test_a_protected_parent_who_resigns_owes_nothing() -> None:
    """D.Lgs. 151/2001 art. 55: the resignation is as for just cause."""
    result = _end(_GONE, None, withheld=True, naspi=NaspiCase.PROTECTED_MATERNITY)
    assert _ASKS_CAUSE not in {i.code for i in result.issues}
    assert not [i for i in result.pay_items if "notice_worker_debt" in i.item_id]
