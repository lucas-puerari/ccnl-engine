"""The sickness and injury of a sub-sector replace those of every section."""

from __future__ import annotations

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.working_time.subsector.rules import with_subsector

_CCNL = "logistica-trasporto-confetra"
_MEMBERS = "cooperazione_soci"


def test_the_members_take_their_own_rules() -> None:
    """No legacy section is left to ask for."""
    ccnl = load_ccnl(_CCNL)
    assert ccnl.work_rules is not None
    own = ccnl.work_rules.subsector_rules[_MEMBERS]
    work = with_subsector(ccnl, _MEMBERS, WorkerCategory.OPERAIO)[0].work_rules

    assert work is not None
    assert work.sickness_rules == own.sickness_rules
    assert work.legacy_section_sickness_rules is None
    assert work.insured_absence is not None
    assert work.insured_absence.injury == own.injury_rules
    assert work.insured_absence.legacy_section_injury is None
    assert work.insured_absence.marriage_leave is not None


def test_another_sub_sector_keeps_the_general_ones() -> None:
    """A craft firm changes neither."""
    ccnl = load_ccnl(_CCNL)
    general = ccnl.work_rules
    work = with_subsector(ccnl, "artigianato", WorkerCategory.OPERAIO)[0].work_rules

    assert general is not None
    assert work is not None
    assert general.legacy_section_sickness_rules is not None
    assert work.legacy_section_sickness_rules == general.legacy_section_sickness_rules
    assert work.insured_absence == general.insured_absence
