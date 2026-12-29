"""Art. 53, signed 2022 PDF pp. 72-73: former worker service counts.

An impiegato at level 3 hired as operaio on 1 January 2021 and transferred
on 1 January 2026 has over five years' recognised service on 10 March 2026.
Renewal 2024 PDF p. 35: the level 3 notice is one month, rather than three
weeks for a new hire on the transfer date. Two completed biennial steps of
EUR 7.75 each bring the month's indemnity to
(1,853.17 + 2 x 7.75) x 13 / 12 = EUR 2,024.39. The transfer does not restart service.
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

pytestmark = pytest.mark.census("tessile-smi")


def test_original_hire_service_decides_notice_after_category_transfer() -> None:
    """The caller's recognised service starts with the original worker hire."""
    worker = Leaver("tessile-smi", "3", date(2021, 1, 1), WorkerCategory.IMPIEGATO)
    due = decision(terminate(worker, date(2026, 3, 10)), "notice_indemnity_due")
    assert due.amount == Decimal("2024.39")
    assert due.inputs["notice_last_day"] == "2026-04-10"
