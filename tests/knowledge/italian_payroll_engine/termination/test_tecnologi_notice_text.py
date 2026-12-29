"""University notice, 2008 arts. 35(4), 42(3), 43, PDF pp. 28, 32.

Sequence art. 2 PDF p. 4 grants the university legal notice periods but
only the sequence tabellare is paid. From March 2026 the entry band is
EUR 2,878.15 (2025-2027 Table B2 PDF p. 22). A notice month includes
one twelfth of the thirteenth: 2,878.15 + 2,878.15 / 12 = 3,118.00
rounded. Two full months cost EUR 6,235.99 (rounding only after
multiplication); one resignation month costs EUR 3,118.00.
No university-area allowance belongs to this technologist.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    DismissalGround,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    length,
    terminate,
)

pytestmark = pytest.mark.census("universita-tecnologi-aran")
_ID = "universita-tecnologi-aran"
_LEVEL = "TECNOLOGO"
_CATEGORY = WorkerCategory.IMPIEGATO
_HIRED = date(2026, 2, 25)
_END = date(2026, 3, 31)


def test_two_months_for_dismissal_and_death() -> None:
    """Art. 43(1),(4) and art. 42(3): both owe substitute notice."""
    worker = Leaver(_ID, _LEVEL, _HIRED, _CATEGORY)
    for cause in (TerminationCause.DISMISSAL, TerminationCause.DEATH):
        result = terminate(worker, _END, cause)
        assert decision(result, "notice_indemnity_due").amount == Decimal("6235.99")


def test_incapacity_exit_owes_substitute_notice() -> None:
    """2008 art. 35(4), p. 28: incapacity exit owes two months' notice."""
    result = terminate(
        Leaver(_ID, _LEVEL, _HIRED, _CATEGORY),
        _END,
        ground=DismissalGround.INCAPACITY,
    )
    assert decision(result, "notice_indemnity_due").amount == Decimal("6235.99")


def test_notice_starts_on_first_or_sixteenth() -> None:
    """Art. 43(3): a notice given on 10 March starts on 16 March."""
    result = terminate(Leaver(_ID, _LEVEL, _HIRED, _CATEGORY), date(2026, 3, 10))
    due = decision(result, "notice_indemnity_due")
    assert due.inputs["notice_first_day"] == "2026-03-16"
    assert due.inputs["notice_last_day"] == "2026-05-15"


def test_resignation_half_length_and_missing_notice() -> None:
    """Art. 43(2)-(4): one month of notice is owed to the employer."""
    assert [
        length(_ID, _LEVEL, months, _CATEGORY, TerminationCause.RESIGNATION)
        for months in (60, 61, 121)
    ] == [(1, 0), (1, 15), (2, 0)]
    result = terminate(
        Leaver(_ID, _LEVEL, _HIRED, _CATEGORY), _END, TerminationCause.RESIGNATION
    )
    assert decision(result, "notice_withheld_from_worker").amount == Decimal("3118.00")
