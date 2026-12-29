"""Fine-only derived cap rejects missing facts and never increases the ceiling."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import Any

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.personal_withholding.fine.derived import rules
from italian_payroll_engine.personal_withholding.fine.models import FineCap


def _terms(
    *,
    weekly: str | None = "36",
    annual: str | None = None,
    hours: str | None = "4",
    chain: bool = True,
    location: bool = True,
    minimum: bool = False,
) -> tuple[Any, Any]:
    source = SimpleNamespace(section="Art. 1") if location else None
    cap = SimpleNamespace(
        hours=None if hours is None else Decimal(hours),
        derived_weekly_hours=None if weekly is None else Decimal(weekly),
        derived_annual_hours=None if annual is None else Decimal(annual),
        of_minimum=minimum,
        provenance=SimpleNamespace(location=source),
    )
    terms = SimpleNamespace(
        chain=(
            SimpleNamespace(
                base=Decimal(1200),
                seniority=Decimal(120),
                allowances_total=Decimal(240),
            )
            if chain
            else None
        )
    )
    return cap, terms


@pytest.mark.parametrize(
    ("weekly", "annual", "hours", "chain", "location"),
    [
        (None, None, "4", True, True),
        ("36", None, None, True, True),
        ("36", None, "4", False, True),
        ("36", None, "4", True, False),
    ],
)
def test_missing_fact_does_not_make_an_hour(
    monkeypatch: pytest.MonkeyPatch,
    weekly: str | None,
    annual: str | None,
    hours: str | None,
    chain: bool,
    location: bool,
) -> None:
    """Without a sourced obligation, monthly pay or provenance, no cap exists."""
    cap, terms = _terms(
        weekly=weekly, annual=annual, hours=hours, chain=chain, location=location
    )
    monkeypatch.setattr(rules, "ccnl_cap", lambda *_: SimpleNamespace(rule=cap))
    assert (
        rules.derived_fine_cap(
            DisciplinaryFineEvent(date(2026, 3, 10), Decimal(100)), terms
        )
        is None
    )


@pytest.mark.parametrize(
    ("weekly", "annual", "minimum", "hours", "expected", "divisor"),
    [
        ("36", None, False, "4", "40.00", "156"),
        (None, "360", False, "4", "208.00", "30"),
        ("36", None, True, "2", "15.38", "156"),
        ("36", None, False, "6", "40.00", "156"),
    ],
)
def test_derived_cap_formula_and_lower_four_hour_bound(
    monkeypatch: pytest.MonkeyPatch,
    weekly: str | None,
    annual: str | None,
    minimum: bool,
    hours: str,
    expected: str,
    divisor: str,
) -> None:
    """EUR 1,560 full pay, EUR 1,200 minimum; annual hours divide by twelve."""
    cap, terms = _terms(weekly=weekly, annual=annual, hours=hours, minimum=minimum)
    monkeypatch.setattr(rules, "ccnl_cap", lambda *_: SimpleNamespace(rule=cap))
    value = rules.derived_fine_cap(
        DisciplinaryFineEvent(date(2026, 3, 10), Decimal(300)), terms
    )
    assert value is not None
    assert value[0] == Decimal(expected)
    assert value[1] == Decimal(divisor)
    assert "hours" in value[3]


def test_no_clause_is_not_a_derived_cap(monkeypatch: pytest.MonkeyPatch) -> None:
    """The feature is off if an agreement has no fine-specific rule."""
    _, terms = _terms()
    monkeypatch.setattr(rules, "ccnl_cap", lambda *_: None)
    assert (
        rules.derived_fine_cap(
            DisciplinaryFineEvent(date(2026, 3, 10), Decimal(100)), terms
        )
        is None
    )


def test_fine_only_fields_require_one_obligation_and_an_hourly_cap() -> None:
    """Reject simultaneous weekly and annual hours, and hours without a ceiling."""
    work_rules = load_ccnl("enti-ricerca-aran").work_rules
    assert work_rules is not None
    base = work_rules.fine_caps[0].model_dump()
    for fields in (
        {
            "derived_weekly_hours": Decimal(36),
            "derived_annual_hours": Decimal(360),
            "hours": Decimal(4),
        },
        {"derived_weekly_hours": Decimal(36), "hours": None},
        {"derived_annual_hours": Decimal(360), "hours": None},
        {
            "derived_weekly_hours": Decimal(36),
            "daily_share": Decimal("0.5"),
            "hours": None,
        },
    ):
        with pytest.raises(ValidationError):
            FineCap.model_validate({**base, **fields})
