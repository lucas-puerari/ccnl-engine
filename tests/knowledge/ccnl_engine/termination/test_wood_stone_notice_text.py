"""Notice from signed 2014 art. 86 p. 69 and 2024 arts. 91, 99 pp. 5-6.

Wood D impiegato with under five years: one calendar month from the next
half-month boundary. Wood D operaio: one calendar month from any day.
Stone 7 operaio: fifteen working days, not fifteen calendar days.
"""

from datetime import date

import pytest

from ccnl_engine.inputs import WorkerCategory
from tests.knowledge.ccnl_engine.termination.builders import Leaver, decision, terminate

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")

_ID = "legno-lapidei-artigianato-confartigianato"


def test_wood_office_notice_starts_on_half_month() -> None:
    """2014 art. 86 p. 69: one month, beginning on the 16th."""
    due = decision(
        terminate(
            Leaver(
                _ID, "D", date(2024, 1, 1), WorkerCategory.IMPIEGATO, subsector="legno"
            ),
            date(2026, 3, 10),
        ),
        "notice_indemnity_due",
    )
    assert due.inputs["notice_first_day"] == "2026-03-16"
    assert due.inputs["notice_last_day"] == "2026-04-15"


def test_wood_manual_notice_can_start_any_day() -> None:
    """2024 art. 91 p. 5: D has one month, any day of the week."""
    due = decision(
        terminate(
            Leaver(
                _ID, "D", date(2024, 1, 1), WorkerCategory.OPERAIO, subsector="legno"
            ),
            date(2026, 3, 10),
        ),
        "notice_indemnity_due",
    )
    assert due.inputs["notice_first_day"] == "2026-03-11"
    assert due.inputs["notice_last_day"] == "2026-04-10"


def test_stone_seventh_level_notice_is_working_days() -> None:
    """2024 art. 99 p. 6: fifteen working days for level seven."""
    due = decision(
        terminate(
            Leaver(
                _ID, "7", date(2024, 1, 1), WorkerCategory.OPERAIO, subsector="lapidei"
            ),
            date(2026, 3, 10),
        ),
        "notice_indemnity_due",
    )
    # Three five-day workweeks correspond to 21 calendar days of notice.
    assert due.inputs["notice_days"] == "21"
    assert due.inputs["notice_last_day"] == "2026-03-31"
