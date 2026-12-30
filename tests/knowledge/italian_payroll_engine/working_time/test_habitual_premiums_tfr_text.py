"""Gross TFR quotas before IVS for the September 2026 premiums."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollEngine, PayrollRun, PeriodInput
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import NightShiftEvent, ShiftKind, ShiftWorkEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from tests.integration.italian_payroll_engine.period.services import (
    test_bundled_contracts as bundle,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import (
    new_hire,
    pricing_category,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_ENGINE = PayrollEngine.bundled()
_DAY = date(2026, 9, 10)
_RUBBER = "gomma-plastica-federazione-gomma-plastica"
_CHEMICAL = "chimica-farmaceutica-federchimica"


def _input(agreement: str, level: str, subsector: str | None = None) -> PeriodInput:
    """Use the bundled full-month facts, with both premiums and IVS observable.

    Returns:
        A September run for a new hire without a second-level premium.
    """
    ccnl = load_ccnl(agreement)
    row = next(item for item in ccnl.levels if item.code == level)
    category = pricing_category(ccnl.parameters.seniority_increments, level)
    return PeriodInput(
        run=PayrollRun.regular(2026, 9),
        payment_date=date(2026, 9, 27),
        employment=Employment(
            ccnl_id=agreement,
            level_code=level,
            category=category or bundle._open_category(ccnl, row.category),
            seniority=new_hire(),
            employment_period=bundle._HIRED,
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
            roles=frozenset(),
        ),
        employer=bundle._employer(ccnl, (subsector,) if subsector else row.subsectors),
        current_year=bundle._ONLY_EMPLOYMENT,
        facts=bundle._facts(agreement, ccnl),
    )


def _assert_tfr(result: PeriodResult, expected_base: Decimal) -> None:
    """Check the exact base, its hand-computed quota and absence of an unread rule."""
    (decision,) = (item for item in result.decisions if item.capability == "tfr")
    assert decision.inputs["base"] == expected_base
    assert decision.inputs["quota"] == (expected_base / Decimal("13.5")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    assert "supplement_tfr_not_read" not in {issue.code for issue in result.issues}


@pytest.mark.parametrize("regular", [True, False])
@pytest.mark.parametrize(
    ("agreement", "level", "sector", "monthly_base", "habitual_share"),
    [
        ("comunicazione-artigianato-confartigianato", "6", None, "1489.48", "135"),
        ("edilizia-ance-impiegati", "1", None, "2067.21", "0"),
        ("impiegati-tecnici-agricoli", "6", None, "1217.23", "135"),
        ("legno-lapidei-artigianato-confartigianato", "F", "legno", "1458.99", "135"),
        ("tessile-smi", "1", None, "1469.68", "0"),
        ("vigilanza-privata-assiv", "6", None, "1293.87", "0"),
    ],
)
def test_ordinary_night_clause(
    agreement: str,
    level: str,
    sector: str | None,
    monthly_base: str,
    habitual_share: str,
    *,
    regular: bool,
) -> None:
    """An independently stated EUR 135 premium adds EUR 10 only if admitted."""
    inputs = _input(agreement, level, sector)
    control = _ENGINE.calculate_period(inputs)
    event = NightShiftEvent(
        _DAY, hours=Decimal(8), supplement_amount=Decimal(135), regular=regular
    )
    result = _ENGINE.calculate_period(
        replace(inputs, facts=replace(inputs.facts, events=(event,)))
    )
    assert result.period_gross - control.period_gross == Decimal(135)
    _assert_tfr(control, Decimal(monthly_base))
    _assert_tfr(
        result, Decimal(monthly_base) + Decimal(habitual_share if regular else 0)
    )


@pytest.mark.parametrize("regular", [True, False])
@pytest.mark.parametrize(
    ("kind", "roles", "percentage_pay", "flat_pay"),
    [
        (ShiftKind.DAY, frozenset(), "2.99", "0"),
        (ShiftKind.NIGHT, frozenset(), "20.91", "10.38"),
        (ShiftKind.NIGHT, frozenset({"ciclo_continuo"}), "29.87", "10.38"),
    ],
)
def test_rubber_rota_percentage_is_separate_from_flat_night_pay(
    kind: ShiftKind,
    roles: frozenset[str],
    percentage_pay: str,
    flat_pay: str,
    *,
    regular: bool,
) -> None:
    """Art. 57 includes 1614.73 / 173 * 8 * 4%, 28% or 40%, not the flat pay.

    The clause names the rota premium, so an occasional shift counts too.
    """
    inputs = _input(_RUBBER, "I")
    event = ShiftWorkEvent(_DAY, hours=Decimal(8), kind=kind, shifts=1, regular=regular)
    result = _ENGINE.calculate_period(
        replace(
            inputs,
            employment=replace(inputs.employment, roles=roles),
            facts=replace(inputs.facts, events=(event,)),
        )
    )
    base = Decimal("1644.73")
    assert result.period_gross == base + Decimal(percentage_pay) + Decimal(flat_pay)
    _assert_tfr(result, base + Decimal(percentage_pay))


@pytest.mark.parametrize("regular", [True, False])
def test_chemical_flat_elements_are_not_rota_percentages(*, regular: bool) -> None:
    """F: EUR 21 equalization and EUR 13.50 flat night pay stay out of Art. 42.

    The clause names the "indennità di turno": its EUR 28.31 always counts.
    """
    inputs = _input(_CHEMICAL, "F", "chimica")
    control = _ENGINE.calculate_period(inputs)
    base = Decimal("1821.46")
    assert control.period_gross == base + Decimal("21.00")
    _assert_tfr(control, base)
    event = ShiftWorkEvent(
        _DAY, hours=Decimal(8), kind=ShiftKind.NIGHT, regular=regular
    )
    result = _ENGINE.calculate_period(
        replace(inputs, facts=replace(inputs.facts, events=(event,)))
    )
    assert result.period_gross - control.period_gross == Decimal("41.81")
    _assert_tfr(result, base + Decimal("28.31"))
