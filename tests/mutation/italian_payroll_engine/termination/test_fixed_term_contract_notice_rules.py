"""Boundaries and direction of notice measured from the agreed term."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.fixed_term.ratio.models import (
    ContractNoticeRatio,
)
from italian_payroll_engine.termination.notice.fixed_term.ratio.rules import (
    contract_band,
)
from italian_payroll_engine.termination.notice.types import NoticeStart


@pytest.mark.parametrize(
    ("length", "cause", "expected"),
    [
        (14, TerminationCause.DISMISSAL, 1),
        (14, TerminationCause.RESIGNATION, None),
        (15, TerminationCause.DISMISSAL, 1),
        (15, TerminationCause.RESIGNATION, 1),
        (44, TerminationCause.DISMISSAL, 3),
        (44, TerminationCause.RESIGNATION, 1),
        (45, TerminationCause.RESIGNATION, 2),
        (451, TerminationCause.DISMISSAL, 30),
        (451, TerminationCause.RESIGNATION, 15),
        (0, TerminationCause.DISMISSAL, None),
    ],
)
def test_contract_day_bounds(
    length: int, cause: TerminationCause, expected: int | None
) -> None:
    """Count both endpoints, cap at 30, and halve only the resignation."""
    first = date(2026, 1, 1)
    # The source of a ratio is not read by the arithmetic.
    rule = ContractNoticeRatio.model_construct(
        contract_days=15,
        maximum_days=30,
        resignation_divisor=2,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )
    band = NoticeBand(
        levels=("L",),
        causes=(cause,),
        months=2,
        starts=NoticeStart.FIRST_OR_SIXTEENTH,
    )
    actual = contract_band(band, rule, first, first + timedelta(days=length - 1), cause)
    assert (None if actual is None else actual.days) == expected
    if actual is not None:
        assert actual.months == 0
        assert actual.starts is NoticeStart.DAY_AFTER
