"""Subsector discovery works without Sunday/holiday provisions."""

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.working_time.subsector.rules import subsectors_of


def test_contract_without_sunday_holidays_keeps_its_subsectors() -> None:
    """Retail remains named even when holiday-only sectors are removed."""
    ccnl = load_ccnl("tessile-smi")
    assert ccnl.work_rules is not None
    work = ccnl.work_rules.model_copy(update={"sunday_holidays": None})
    without_holidays = ccnl.model_copy(update={"work_rules": work})
    assert subsectors_of(without_holidays) == frozenset({"retail_distribution"})
