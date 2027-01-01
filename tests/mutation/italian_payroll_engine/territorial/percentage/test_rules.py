"""The allowances a territorial table adds to hourly percentage bases."""

from __future__ import annotations

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.territorial.percentage.rules import with_counted_allowances
from tests.mutation.italian_payroll_engine.territorial.builders import PROVENANCE, table


def test_monthly_agreement_is_unchanged_when_table_counts_allowance() -> None:
    """An agreement with no hourly pay cannot have an hourly base amended."""
    ccnl = load_ccnl("edilizia-ance-impiegati")
    assert ccnl.parameters.hourly_pay is None
    local = table(
        counted_allowances=[
            {"code": "local", "percentages": ["P"], "provenance": PROVENANCE}
        ]
    )
    assert with_counted_allowances(ccnl, local) is ccnl


def test_empty_counted_allowances_leave_agreement_unchanged() -> None:
    """A table adding no allowances leaves the agreement itself untouched."""
    ccnl = load_ccnl("edilizia-ance")
    assert ccnl.parameters.hourly_pay is not None
    assert with_counted_allowances(ccnl, table()) is ccnl


def test_only_named_new_allowances_join_percentage_base() -> None:
    """An existing allowance is not duplicated and an unrelated one is excluded."""
    ccnl = load_ccnl("edilizia-ance")
    hourly = ccnl.parameters.hourly_pay
    assert hourly is not None
    percentage = hourly.percentages[0].model_copy(
        update={"code": "P", "base_allowances": ("existing",)}
    )
    hourly = hourly.model_copy(update={"percentages": (percentage,)})
    parameters = ccnl.parameters.model_copy(update={"hourly_pay": hourly})
    ccnl = ccnl.model_copy(update={"parameters": parameters})
    local = table(
        counted_allowances=[
            {"code": "existing", "percentages": ["P"], "provenance": PROVENANCE},
            {"code": "new", "percentages": ["P"], "provenance": PROVENANCE},
            {"code": "other", "percentages": ["OTHER"], "provenance": PROVENANCE},
        ]
    )

    result = with_counted_allowances(ccnl, local).parameters.hourly_pay
    assert result is not None
    assert result.percentages[0].base_allowances == ("existing", "new")
    assert ccnl.parameters.hourly_pay == hourly
