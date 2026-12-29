"""The flexibility permits a sub-sector sets in place of the CCNL's.

Commercio, agenti immobiliari FIMAA protocol art. 5: 45 minutes a week up
to 44 hours, 70 up to 48; the other sub-sectors keep the programmes of arts.
140 to 142 of the general text.
"""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.working_time.subsector.rules import with_subsector

_CCNL = load_ccnl("commercio-confcommercio")


def test_the_fimaa_employer_takes_the_flexibility_of_its_protocol() -> None:
    """The leave rules of the CCNL with the permits of art. 5, the rest kept."""
    ccnl, _ = with_subsector(_CCNL, "agenti_immobiliari", None, level_code="4")
    work, general = ccnl.work_rules, _CCNL.work_rules
    assert work is not None
    assert general is not None
    assert work.leave_rules is not None
    assert general.leave_rules is not None
    flex = work.leave_rules.flexibility

    assert flex is not None
    assert [(b.up_to_hours, b.minutes) for b in flex.bands] == [
        (Decimal(44), Decimal(45)),
        (Decimal(48), Decimal(70)),
    ]
    assert flex != general.leave_rules.flexibility
    assert work.leave_rules == general.leave_rules.model_copy(
        update={"flexibility": flex}
    )
    assert work.sickness_rules == general.sickness_rules


def test_another_sub_sector_keeps_the_leave_rules() -> None:
    """The parking employers and the main sector have the general one."""
    for subsector in ("sosta_parcheggi", None):
        ccnl, _ = with_subsector(_CCNL, subsector, None, level_code="4")
        assert ccnl.work_rules is not None
        assert _CCNL.work_rules is not None
        assert ccnl.work_rules.leave_rules == _CCNL.work_rules.leave_rules
        assert ccnl.work_rules.leave_rules is not None
        assert ccnl.work_rules.leave_rules.flexibility is not None


def test_no_leave_rules_get_no_flexibility() -> None:
    """A CCNL without leave rules stays without them."""
    assert _CCNL.work_rules is not None
    bare = _CCNL.model_copy(
        update={"work_rules": _CCNL.work_rules.model_copy(update={"leave_rules": None})}
    )
    ccnl, _ = with_subsector(bare, "agenti_immobiliari", None, level_code="4")

    assert ccnl.work_rules is not None
    assert ccnl.work_rules.leave_rules is None
