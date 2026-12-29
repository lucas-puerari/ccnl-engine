"""Ends of Unionmeccanica-Confapi in which the notice is paid or is not due.

CCNL of 3 July 2017.  Art. 26 (p. 97): after more than fifteen days of
suspension without pay the worker 'può risolvere il rapporto di lavoro con
diritto al trattamento di fine rapporto e alla indennità di mancato
preavviso'; art. 39 (p. 113) gives the same for a pay more than fifteen
days late.  It is a resignation for just cause: the indemnity is the one of a
dismissal.  Art. 74 (p. 169): a dismissal for a grave breach is without notice.  Art. 3
(p. 29): in the probation either party ends the contract without notice.  Art.
76 (p. 171): at a death the notice indemnity is paid 'secondo le disposizioni
previste nell'art. 2122 del c.c.'.

Level 5, hired on 1 January 2024, two years and nine months of service: a month
and a half of 2,285.84 with the thirteenth, 1.5 x 2,285.84 x 13 / 12 =
3,714.49.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import TerminationCause
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

pytestmark = pytest.mark.census("metalmeccanico-confapi")

_END = date(2026, 9, 30)


@pytest.mark.parametrize(
    ("cause", "just", "amount"),
    [
        pytest.param(
            TerminationCause.RESIGNATION, True, "3714.49", id="suspended-or-unpaid"
        ),
        pytest.param(TerminationCause.DISMISSAL, False, "3714.49", id="dismissal"),
        pytest.param(TerminationCause.DEATH, False, "3714.49", id="death"),
    ],
)
def test_the_indemnity_of_who_ends_without_notice(
    cause: TerminationCause, just: bool, amount: str
) -> None:
    """The indemnity in the final pay."""
    result = run(
        9, NoticeIndemnityEvent(_END), ended=_END, ended_by=cause, just_cause=just
    )
    assert paid(result, "_evt0") == Decimal(amount)


def test_a_dismissal_without_notice_owes_nothing() -> None:
    """No event is sent and the final pay has no indemnity."""
    result = run(9, ended=_END, just_cause=True)
    assert not [i for i in result.pay_items if "notice" in i.item_id]
    assert (
        result.period_gross
        < run(9, NoticeIndemnityEvent(_END), ended=_END).period_gross
    )
