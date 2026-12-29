"""Notice from signed 2014 art. 86 p. 69 and 2024 arts. 91, 99 pp. 5-6.

Wood D impiegato with under five years: one calendar month from the next
half-month boundary. Wood D operaio: one calendar month from any day.
Stone 7 operaio: fifteen working days, not fifteen calendar days.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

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


@pytest.mark.parametrize(
    ("hire_date", "expected_days"),
    [
        (date(2016, 3, 10), "46"),
        (date(2016, 3, 9), "61"),
    ],
)
def test_wood_office_ten_year_boundary(hire_date: date, expected_days: str) -> None:
    """Art. 86: exactly ten years is still in the middle notice band."""
    due = decision(
        terminate(
            Leaver(_ID, "D", hire_date, WorkerCategory.IMPIEGATO, subsector="legno"),
            date(2026, 3, 10),
        ),
        "notice_indemnity_due",
    )
    assert due.inputs["notice_days"] == expected_days


def test_wood_a_short_service_uses_longer_2024_band() -> None:
    """2024 art. 91 lists A at two months; art. 86 gives only 1.5."""
    due = decision(
        terminate(
            Leaver(
                _ID, "A", date(2024, 1, 1), WorkerCategory.IMPIEGATO, subsector="legno"
            ),
            date(2026, 3, 10),
        ),
        "notice_indemnity_due",
    )
    assert due.inputs["notice_days"] == "61"


def test_as_quadro_long_service_uses_worker_favourable_band() -> None:
    """After ten years art. 86 A-B is longer than art. 91 ex-operai."""
    due = decision(
        terminate(
            Leaver(
                _ID, "AS", date(2015, 1, 1), WorkerCategory.QUADRO, subsector="legno"
            ),
            date(2026, 3, 10),
        ),
        "notice_indemnity_due",
    )
    assert due.inputs["notice_days"] == "76"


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


def test_stone_notice_skips_easter_monday() -> None:
    """Art. 99 p. 6: fifteen working days skip Easter Monday, 6 April."""
    due = decision(
        terminate(
            Leaver(
                _ID, "7", date(2024, 1, 1), WorkerCategory.OPERAIO, subsector="lapidei"
            ),
            date(2026, 4, 3),
        ),
        "notice_indemnity_due",
    )
    assert due.inputs["notice_first_day"] == "2026-04-04"
    assert due.inputs["notice_last_day"] == "2026-04-27"
    assert due.inputs["notice_days"] == "24"


def test_wood_office_notice_after_midmonth_starts_at_month_end() -> None:
    """Art. 86 p. 69: disdetta on 20 March starts at the end of March."""
    due = decision(
        terminate(
            Leaver(
                _ID, "D", date(2024, 1, 1), WorkerCategory.IMPIEGATO, subsector="legno"
            ),
            date(2026, 3, 20),
        ),
        "notice_indemnity_due",
    )
    assert due.inputs["notice_first_day"] == "2026-04-01"
    assert due.inputs["notice_last_day"] == "2026-04-30"


def test_wood_manual_f_has_fifteen_days_not_a_month() -> None:
    """2024 art. 91 p. 5: F gets fifteen days from any day, D a month."""

    def worker(level: str) -> Leaver:
        """Build a manual worker.

        Returns:
            The manual worker at the stated rank.
        """
        return Leaver(
            _ID, level, date(2024, 1, 1), WorkerCategory.OPERAIO, subsector="legno"
        )

    f = decision(terminate(worker("F"), date(2026, 3, 10)), "notice_indemnity_due")
    d = decision(terminate(worker("D"), date(2026, 3, 10)), "notice_indemnity_due")
    assert f.inputs["notice_first_day"] == "2026-03-11"
    assert f.inputs["notice_last_day"] == "2026-03-25"
    assert f.inputs["notice_days"] == "15"
    assert d.inputs["notice_days"] == "31"


def test_stone_office_notice_starts_at_the_next_half_month() -> None:
    """Art. 99 p. 6: an act on 10 March starts on 16 March, not 11 March."""
    due = decision(
        terminate(
            Leaver(
                _ID,
                "5",
                date(2024, 1, 1),
                WorkerCategory.IMPIEGATO,
                subsector="lapidei",
            ),
            date(2026, 3, 10),
        ),
        "notice_indemnity_due",
    )
    assert due.inputs["notice_first_day"] == "2026-03-16"
    assert due.inputs["notice_last_day"] == "2026-04-15"
    assert due.amount == Decimal("1875.75")


def test_stone_paid_notice_does_not_extend_tfr_seniority() -> None:
    """Art. 99 p. 6: an indemnified month is not an extra month of service."""
    result = terminate(
        Leaver(
            _ID,
            "5",
            date(2026, 1, 1),
            WorkerCategory.IMPIEGATO,
            subsector="lapidei",
        ),
        date(2026, 3, 31),
    )
    due = decision(result, "notice_indemnity_due")
    (tfr,) = (item for item in result.decisions if item.capability == "tfr")
    assert due.amount == Decimal("1861.94")
    assert due.inputs["notice_last_day"] == "2026-04-30"
    assert tfr.inputs["quota"] == Decimal("171.82")
