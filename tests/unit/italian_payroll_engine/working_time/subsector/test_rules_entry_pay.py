"""The entry pay a sub-sector sets in place of the CCNL's.

Logistica, craft section art. 5: 85% of the minimo in the first year, for the
craft firms alone.
"""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.apprenticeship.models import UnderClassificationPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.models import EntryPay
from italian_payroll_engine.working_time.subsector.models import SubsectorRules
from italian_payroll_engine.working_time.subsector.rules import with_subsector

_CCNL = load_ccnl("logistica-trasporto-confetra")
_GENERAL = EntryPay(
    periods=(UnderClassificationPeriod(months_from=0, months_until=9, levels_below=1),)
)


def test_the_craft_firm_takes_the_entry_pay_of_its_section() -> None:
    """In place of a general one; the other firms keep the general one."""
    ccnl = _CCNL.model_copy(update={"entry_pay": _GENERAL})
    craft, _ = with_subsector(ccnl, "artigianato", None)
    assert craft.entry_pay is not None
    assert craft.entry_pay.periods[0].percentage == Decimal("0.85")
    main, _ = with_subsector(ccnl, None, None)
    assert main.entry_pay == _GENERAL


def test_a_section_without_an_entry_pay_keeps_the_general_one() -> None:
    """A sub-sector that sets other rules leaves the entry pay as it is."""
    assert _CCNL.work_rules is not None
    work = _CCNL.work_rules.model_copy(
        update={"subsector_rules": {"artigianato": SubsectorRules()}}
    )
    ccnl = _CCNL.model_copy(update={"entry_pay": _GENERAL, "work_rules": work})
    assert with_subsector(ccnl, "artigianato", None)[0].entry_pay == _GENERAL
