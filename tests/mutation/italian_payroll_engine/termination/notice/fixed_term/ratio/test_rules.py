"""Days of notice in proportion to the days of a fixed term."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.fixed_term.ratio.rules import (
    contract_band,
)

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.fixed_term.ratio.models import (
        ContractNoticeRatio,
    )

_BAND = NoticeBand(
    levels=("1",),
    causes=(TerminationCause.DISMISSAL,),
    months=2,
    indemnity_months=Decimal(2),
)


def _ratio() -> ContractNoticeRatio:
    """University art. 105 c. 4: a day per 15, at most 30, halved to resign.

    Returns:
        The bundled clause.
    """
    work = load_ccnl("universita-aran").work_rules
    assert work is not None
    assert work.notice is not None
    assert work.notice.fixed_term_contract_notice is not None
    return work.notice.fixed_term_contract_notice


def test_a_contract_of_one_day_gives_one_day() -> None:
    """A partial block counts as a day when the employer owes it."""
    day = date(2026, 1, 1)

    band = contract_band(_BAND, _ratio(), day, day, TerminationCause.DISMISSAL)

    assert band is not None
    assert (band.months, band.days, band.indemnity_months) == (0, 1, None)


@pytest.mark.parametrize("cause", ["dismissal", "resignation"])
def test_the_days_are_whole(cause: str) -> None:
    """365 days are 24 whole blocks of 15 and 5 days over.

    The employer owes 25 days; the worker 24 halved, 12.
    """
    band = contract_band(
        _BAND,
        _ratio(),
        date(2026, 1, 1),
        date(2026, 12, 31),
        TerminationCause(cause),
    )

    assert band is not None
    assert type(band.days) is int
    assert band.days == {"dismissal": 25, "resignation": 12}[cause]
