"""The notice of a surtax computed on the rates of an earlier year."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.surtax.table.rules import (
    PRIOR_YEAR_RATES_ISSUE,
    SurtaxTable,
)

_TABLE = SurtaxTable(
    capability="addizionale_comunale",
    unknown_issue="municipal_surtax_unknown",
    code="F205",
    name="Milano",
    ruleset=None,
    tax_year=2026,
    taxable_income=Decimal(30_000),
)


@pytest.mark.parametrize(
    ("stated", "named"),
    [
        pytest.param("2023", "2023", id="the-year-of-the-row"),
        pytest.param(None, "2025", id="not-stated-the-year-before"),
    ],
)
def test_the_notice_names_the_years(stated: str | None, named: str) -> None:
    """Rates of an earlier year serve the surtax of 2026 and the acconto of 2027."""
    decision = (
        _TABLE.decide("prior_year_rates_applied", Decimal(240))
        if stated is None
        else _TABLE.decide("prior_year_rates_applied", Decimal(240), rates_year=stated)
    )
    (issue,) = _TABLE.issues_of(decision)

    assert issue.code == PRIOR_YEAR_RATES_ISSUE
    assert f"holds the rates of {named} for code 'F205'" in issue.message
    assert "the surtax of 2026 and the acconto of 2027" in issue.message
