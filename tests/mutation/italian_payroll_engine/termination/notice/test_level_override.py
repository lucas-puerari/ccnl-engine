"""Notice table substitution requires both the stated cohort and its level."""

from __future__ import annotations

from datetime import date

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import DismissalGround, TerminationCause
from italian_payroll_engine.termination.notice.services import notice_table
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    terminate,
)


def test_level_override_uses_the_bands_without_changing_salary() -> None:
    """Matching both dimensions selects the alternate table and source."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.notice is not None
    rules = work.notice
    roles = frozenset({"integration_2019"})
    assert rules.level_override("1e2A", frozenset()) is None
    assert rules.level_override("3A1", roles) is None
    clause = rules.level_override("1e2A", roles)
    assert clause is not None
    assert clause.table_level == "3A1"
    assert notice_table(rules, "1e2A", roles, fixed_term=False) == (
        "3A1",
        clause.provenance.location,
    )
    assert notice_table(rules, "1e2A", None, fixed_term=False) == (
        "1e2A",
        rules.provenance.location,
    )
    assert notice_table(None, "1e2A", roles, fixed_term=False) == ("1e2A", None)
    result = terminate(
        Leaver("bancari-abi", "1e2A", date(2019, 3, 31), roles=roles),
        date(2026, 3, 31),
        TerminationCause.DISMISSAL,
        ground=DismissalGround.INCAPACITY,
    )
    assert any(d.source == clause.provenance.location for d in result.decisions)
