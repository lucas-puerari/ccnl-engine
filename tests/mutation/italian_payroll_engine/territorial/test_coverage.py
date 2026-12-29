"""Where a family has tables: in every province, or in the listed ones only."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.territorial.models import TerritorialElement
from italian_payroll_engine.territorial.rules import with_territorial_elements
from tests.mutation.italian_payroll_engine.territorial.builders import (
    PROVENANCE,
    element,
    series,
    table,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.territorial.rules import TerritorialOutcome

_DAY = date(2026, 3, 1)


def _ccnl(coverage: str) -> CCNL:
    ccnl = load_ccnl("edilizia-ance")
    meta = ccnl.meta.model_copy(update={"territorial_coverage": coverage})
    return ccnl.model_copy(update={"meta": meta})


def _apply(ccnl: CCNL, province: str | None) -> TerritorialOutcome:
    evr = element("evr", "monthly_allowance", value=series("50.00"))
    return with_territorial_elements(
        ccnl, (table(evr),), province, WorkerCategory.OPERAIO, "1", _DAY
    )


def test_every_province_is_the_default() -> None:
    """Edilizia ANCE keeps a gap for a province without a Cassa Edile."""
    assert load_ccnl("edilizia-ance").meta.territorial_coverage == "every_province"


def test_panificazione_lists_its_provinces() -> None:
    """Panificazione reads the Veneto table and owes nothing elsewhere."""
    meta = load_ccnl("panificazione-artigianato-confartigianato").meta
    assert meta.territorial_family == "panificazione-artigianato"
    assert meta.territorial_coverage == "listed_provinces"


def test_a_listed_family_owes_nothing_in_an_uncovered_province() -> None:
    """Ragusa under listed provinces: the CCNL unchanged, no gap."""
    ccnl = _ccnl("listed_provinces")
    outcome = _apply(ccnl, "IT-RG")
    assert outcome.ccnl is ccnl
    assert (outcome.gap, outcome.table, outcome.unpriced) == (None, None, ())


def test_every_province_names_an_uncovered_province() -> None:
    """Ragusa under every province: the CCNL unchanged, the table missing."""
    ccnl = _ccnl("every_province")
    outcome = _apply(ccnl, "IT-RG")
    assert outcome.ccnl is ccnl
    assert outcome.gap == "territorial_table_missing"


def test_a_listed_family_still_names_an_unknown_province() -> None:
    """No province: the gap stays, the issue decides how much it weighs."""
    ccnl = _ccnl("listed_provinces")
    outcome = _apply(ccnl, None)
    assert outcome.ccnl is ccnl
    assert outcome.gap == "work_province_unknown"


def test_a_listed_family_pays_a_covered_province() -> None:
    """Modena under listed provinces: the EVR of the table is paid."""
    outcome = _apply(_ccnl("listed_provinces"), "IT-MO")
    assert outcome.gap is None
    codes = [a.code for a in outcome.ccnl.level_by_code("1").fixed_allowances]
    assert codes[-1] == "evr"


def test_listed_provinces_needs_a_family() -> None:
    """A coverage without a family has no tables to list."""
    meta = load_ccnl("edilizia-ance").meta
    data = meta.model_dump(mode="json")
    with pytest.raises(ValidationError, match="needs a territorial_family"):
        type(meta).model_validate({
            **data,
            "territorial_family": None,
            "territorial_coverage": "listed_provinces",
        })
    unlisted = type(meta).model_validate({**data, "territorial_family": None})
    assert unlisted.territorial_coverage == "every_province"


def test_an_unknown_coverage_is_rejected() -> None:
    """Only the two coverages exist."""
    meta = load_ccnl("edilizia-ance").meta
    data = meta.model_dump(mode="json")
    with pytest.raises(ValidationError):
        type(meta).model_validate({**data, "territorial_coverage": "some"})


@pytest.mark.parametrize("kind", ["hourly_allowance", "daily_allowance"])
def test_only_a_monthly_allowance_loses_days_of_absence(kind: str) -> None:
    """The divisor splits a monthly amount into days."""
    with pytest.raises(ValidationError, match="only a monthly allowance loses"):
        TerritorialElement.model_validate({
            "code": "ert",
            "description": "ERT",
            "kind": kind,
            "value": series("1.00"),
            "absence_day_divisor": 26,
            "provenance": PROVENANCE,
        })


def test_a_monthly_allowance_may_lose_days_of_absence() -> None:
    """A monthly allowance takes a divisor of at least one; none by default."""
    data = element("ert", "monthly_allowance", value=series("1.00"))
    assert TerritorialElement.model_validate(data).absence_day_divisor is None
    flagged = TerritorialElement.model_validate({**data, "absence_day_divisor": 26})
    assert flagged.absence_day_divisor == 26
    with pytest.raises(ValidationError):
        TerritorialElement.model_validate({**data, "absence_day_divisor": 0})


@pytest.mark.parametrize("kind", ["monthly_allowance", "daily_allowance"])
def test_only_an_hourly_allowance_has_a_cap_of_hours(kind: str) -> None:
    """A month and a day are not paid by the hour."""
    with pytest.raises(ValidationError, match="only an hourly allowance has a cap"):
        TerritorialElement.model_validate(
            element("evr", kind, value=series("1.00"), month_hours_cap=173)
        )
