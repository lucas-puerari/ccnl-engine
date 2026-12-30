"""Direct checks of national parental day equivalents by role."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl


def test_equivalent_parental_day_uses_the_matching_role() -> None:
    """The signed schedule gives 7.5 hours normally and 8 for complementary work."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    clause = work.parental_hourly
    assert clause is not None
    assert clause.equivalent_day(frozenset()) == Decimal("7.5")
    assert clause.equivalent_day(frozenset({"different"})) == Decimal("7.5")
    assert clause.equivalent_day(frozenset({"complementary_activity"})) == Decimal(8)
    unregulated = clause.model_copy(update={"day_hours": None, "day_hours_by_role": {}})
    assert unregulated.equivalent_day(frozenset()) is None
