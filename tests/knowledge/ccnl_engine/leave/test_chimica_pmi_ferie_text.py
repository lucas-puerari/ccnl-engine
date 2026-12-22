"""Chimica PMI art. 21 (Chimica - Concia, testo 2010, PDF pp. 149-150).

"A. fino a 10 anni: 4 settimane.  B. da oltre 10 a 18 anni: - lavoratori di
cui al gruppo 4) dell'art. 11: 4 settimane + 3 giorni [...] - lavoratori di
cui gruppi 1), 2) e 3) dell'art. 11; 5 settimane; C. oltre i 18 anni: -
lavoratori di cui al gruppo 4) dell'art. 11: 5 settimane".  A week is five
working days (p. 150); group 4 are the operai.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.inputs import WorkerCategory

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_DAY = date(2026, 3, 1)


@pytest.mark.parametrize(
    ("months", "operai", "others"),
    [(0, 20, 20), (119, 20, 20), (120, 23, 25), (215, 23, 25), (216, 25, 25)],
)
def test_the_ferie_by_group_and_seniority(
    months: int, operai: int, others: int
) -> None:
    """Operai 20, 23, 25 days; impiegati, quadri and intermedi 20, 25."""
    work = load_ccnl("chimica-affini-pmi-unionchimica").work_rules
    assert work is not None
    assert work.leave_rules is not None
    operaio = work.leave_rules_by_category[WorkerCategory.OPERAIO]

    assert (
        operaio.annual_days(months, _DAY),
        work.leave_rules.annual_days(months, _DAY),
    ) == (Decimal(operai), Decimal(others))
