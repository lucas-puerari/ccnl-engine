"""Month-boundary notice excludes the waiting days from indemnity."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.rules import first_day, notice_period
from italian_payroll_engine.termination.notice.types import NoticeStart

_START = NoticeStart.FIFTEENTH_OR_MONTH_END


@pytest.mark.parametrize(
    ("received", "start"),
    [
        (date(2028, 2, 14), date(2028, 2, 15)),
        (date(2028, 2, 15), date(2028, 2, 29)),
        (date(2028, 2, 16), date(2028, 2, 29)),
        (date(2028, 2, 28), date(2028, 2, 29)),
        (date(2028, 2, 29), date(2028, 3, 15)),
        (date(2028, 3, 1), date(2028, 3, 15)),
    ],
)
def test_boundary_excludes_waiting_days(received: date, start: date) -> None:
    """The next boundary starts the band and only its days can be owed."""
    band = NoticeBand(levels=("1",), causes=(TerminationCause.DISMISSAL,), days=15)
    assert first_day(_START, received) == start
    period = notice_period(band, received, _START)
    assert period.first_day == start
    assert period.added_days == 0
    assert period.unworked_days(received) == 15
    assert period.unworked_days(start) == 14
    assert period.unworked_days(period.last_day) == 0


def test_unknown_start_is_rejected() -> None:
    """A misspelled start must not silently become day-after notice."""
    with pytest.raises(ValidationError, match="starts"):
        NoticeBand.model_validate(
            {"levels": ["1"], "causes": ["dismissal"], "days": 15, "starts": "half"}
        )
