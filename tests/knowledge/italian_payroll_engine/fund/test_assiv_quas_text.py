"""2013 art. 33, PDF p. 43: QuAS EUR 350 employer and EUR 56 worker yearly.

The existing annual-fund mechanism charges twelfths each month: 350/12
rounds to EUR 29.17; 56/12 rounds to EUR 4.67. The 2023 renewal p. 29
excludes Quadri from FASIV, while level 4 retains its EUR 10 employer share.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_quadri_quas_is_not_fasiv() -> None:
    """The signed yearly shares belong to the quadro, not the guard."""
    employer = EmployerProfile(
        headcount=Headcount(10),
        contractual_funds=frozenset({"quas", "fasiv", "ebn", "coasco"}),
    )
    common: dict[str, object] = {
        "ccnl_id": "vigilanza-privata-assiv",
        "month": 4,
        "employment_period": EmploymentPeriod(date(2026, 1, 1)),
        "employer": employer,
    }
    quadro = commercio_run(
        level_code="Q",
        category=WorkerCategory.QUADRO,
        **common,  # type: ignore[arg-type]
    )
    guard = commercio_run(
        level_code="4",
        category=WorkerCategory.OPERAIO,
        **common,  # type: ignore[arg-type]
    )
    amounts = {
        item.entry_id.removeprefix("quas_2026-04-regular_"): item.amount
        for item in quadro.ledger_entries
        if item.entry_id.startswith("quas_2026-04-regular_")
    }
    # The solidarity contribution to INPS: 10% of 29.17.
    assert amounts == {
        "er": Decimal("29.17"),
        "solidarity": Decimal("2.92"),
        "emp": Decimal("4.67"),
    }
    assert not any("fasiv_" in e.entry_id for e in quadro.ledger_entries)
    assert not any("quas_" in e.entry_id for e in guard.ledger_entries)
    assert any(
        e.entry_id.startswith("fasiv_")
        and e.entry_id.endswith("_er")
        and e.amount == Decimal(10)
        for e in guard.ledger_entries
    )
