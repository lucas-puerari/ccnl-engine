"""The holiday clause of an employer of a legacy section, and its missing fact.

Logistica 3rd Super, a worker hired in 2026: 1970.37 and 30.00 of EPA are
2000.37 a month, 90.93 on a 22nd and 76.94 on a 26th.
"""

from __future__ import annotations

from types import SimpleNamespace

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.sunday_holiday.rules import clause_of

_CCNL = "logistica-trasporto-confetra"


def test_the_clause_of_the_section() -> None:
    """The legacy clause only for an employer that states it, where there is one."""

    def clause(ccnl_id: str, legacy: bool | None) -> object:
        ccnl = load_ccnl(ccnl_id)
        return clause_of(
            SimpleNamespace(  # type: ignore[arg-type]
                contract=SimpleNamespace(ccnl=ccnl),
                request=SimpleNamespace(
                    employer=SimpleNamespace(
                        legacy_section_applicable=legacy, subsector=None
                    ),
                    roles=None,
                ),
                worker_category=None,
            )
        )

    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.sunday_holidays is not None
    own = work.sunday_holidays
    assert clause(_CCNL, None) == own
    assert clause(_CCNL, False) == own
    assert clause(_CCNL, True) == own.legacy_section
    cement = "cemento-calce-gesso-industria"
    assert clause(cement, True) == clause(cement, None)
