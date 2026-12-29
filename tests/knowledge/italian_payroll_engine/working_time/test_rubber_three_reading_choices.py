"""Signed 2020 pp. 24-25, 41, 45-47, 94: three settled payroll rows."""

from __future__ import annotations

import json
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
AGREEMENT_DIR = ROOT / "src/italian_payroll_engine/knowledge/agreement"
AGREEMENT = AGREEMENT_DIR / "gomma-plastica-federazione-gomma-plastica.json"


def _finding(review_id: str) -> str:
    data = json.loads(AGREEMENT.read_text())
    review = next(r for r in data["verification"]["reviews"] if r["id"] == review_id)
    assert review["checked"]
    assert all(" " not in path for path in review["checked"])
    finding: str = review["findings"][0]
    return finding


def _cents(amount: Decimal) -> Decimal:
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def test_future_holiday_is_not_a_closed_list() -> None:
    """A newly established holiday earns the additional quota on overlap."""
    finding = _finding("2026-12-27-ai-rubber-future-holidays-open-list")
    assert "le altre che eventualmente, in sostituzione o in aggiunta" in finding
    assert "venissero stabilite" in finding
    minimum_and_substitute = Decimal("1614.73") + Decimal(30)
    assert _cents(minimum_and_substitute / 25) == Decimal("65.79")


def test_actual_hours_of_worker_schedule_choice() -> None:
    """The clause measures absence against the worker's scheduled hours."""
    finding = _finding("2026-12-27-ai-rubber-absence-schedule-choice")
    assert "ore lavorative ... secondo l'intero orario contrattuale" in finding
    per_hour = Decimal("2162.08") / Decimal(184)
    assert _cents(per_hour * 8) == Decimal("94.00")
    assert _cents(per_hour * Decimal("7.8")) == Decimal("91.65")
    full_day = Decimal("2162.08") / Decimal("179.4") * Decimal("7.8")
    assert _cents(full_day) == Decimal("94.00")


def test_half_month_probation_choice() -> None:
    """The signed midpoint can exceed the wages for days actually worked."""
    finding = _finding("2026-12-27-ai-rubber-probation-half-month-choice")
    assert "fino alla metà o alla fine del mese in corso" in finding
    assert _cents(Decimal("2021.12") / 2) == Decimal("1010.56")
    assert _cents(Decimal("2021.12") / 22 * 7) == Decimal("643.08")
    assert Decimal("1010.56") - Decimal("643.08") == Decimal("367.48")
