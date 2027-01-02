"""The notice of the minimum profit a role would have."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.piecework.handlers import _table_notices
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_DAY = date(2026, 9, 30)
_CCNL = load_ccnl("metalmeccanico-confapi")


@pytest.mark.parametrize(
    ("roles", "notices"),
    [(None, 1), (frozenset(), 0), (frozenset({"oreficeria"}), 0)],
)
def test_the_role_table_is_noticed_only_when_the_roles_are_not_stated(
    roles: frozenset[str] | None, notices: int
) -> None:
    """Level 3: goldsmiths have a share of their own, stated or not."""
    rules = present(present(_CCNL.work_rules).piecework)
    terms = HourlyTerms(ccnl=_CCNL, level_code="3", roles=roles)

    found = _table_notices(rules, terms, _DAY)

    assert len(found) == notices
    for issue in found:
        assert issue.code == "piecework_other_minimum"
        assert issue.capability == "piecework"
        assert issue.blocks is False
        assert "'oreficeria'" in issue.message
        assert "1.30%" in issue.message
