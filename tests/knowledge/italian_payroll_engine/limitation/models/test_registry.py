"""The limitation registry of the bundle: complete, consistent, executable.

Every simplification note of a CCNL states its monetary impact, and every
one that can move an amount declares a limitation (the CCNL model rejects
the file otherwise).  Here the registry is checked across files: each
capability exists in the registry of the year, each engine limitation is
raised by the code that holds it, and its rulesets are exactly the CCNLs
whose data can take its code path.
"""

from __future__ import annotations

import ast
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.absence.insured.parental.handlers import (
    PARENTAL_INCOME_LIMITATION,
)
from italian_payroll_engine.agreement.facade import NoteKind
from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipPercentage,
    ApprenticeshipUnderClassification,
)
from italian_payroll_engine.apprenticeship.rules import MIDPOINT_VARIANT
from italian_payroll_engine.assurance.ruleset.services import (
    PROVISIONAL_INPS_RULESET,
    PROVISIONAL_RULESET,
)
from italian_payroll_engine.capability.loaders import (
    load_capability_catalog,
)
from italian_payroll_engine.limitation.loaders import load_engine_limitations
from italian_payroll_engine.limitation.models import (
    HOLDING,
    LimitationStatus,
    MonetaryImpact,
)
from italian_payroll_engine.period.repositories import (
    BundledKnowledgeRepository,
)
from italian_payroll_engine.seniority.rules import APPRENTICE_SENIORITY_VARIANT

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL


@pytest.fixture(scope="module")
def ccnls() -> tuple[CCNL, ...]:
    """Return every bundled CCNL.

    Returns:
        The CCNLs of the bundle.
    """
    repo = BundledKnowledgeRepository()
    return tuple(
        repo.load_ccnl(info.ccnl_id)
        for info in PayrollEngine.bundled().list_contracts()
    )


def test_every_monetary_simplification_is_mapped(ccnls: tuple[CCNL, ...]) -> None:
    """Every simplification with a monetary impact is a registry limitation."""
    notes = [
        note
        for ccnl in ccnls
        for note in ccnl.coverage.notes
        if note.kind is NoteKind.SIMPLIFICATION
    ]
    monetary = [n for n in notes if n.monetary_impact is not MonetaryImpact.NO]
    assert len(notes) >= 212
    assert all(note.limitation is not None for note in monetary)
    # A note without impact may keep its entry: the engine refuses those months.
    mapped = [note for note in notes if note.limitation is not None]
    assert sum(len(ccnl.limitations) for ccnl in ccnls) == len(mapped)


@pytest.mark.parametrize("year", [2026, 2027])
def test_limitations_name_registry_capabilities(
    ccnls: tuple[CCNL, ...], year: int
) -> None:
    """A limitation limits a capability every bundled registry holds."""
    features = {e.feature for e in load_capability_catalog(year).capabilities}
    limitations = [
        *load_engine_limitations(),
        *(lim for ccnl in ccnls for lim in ccnl.limitations),
    ]
    assert {lim.capability for lim in limitations} <= features


_APPRENTICE_SENIORITY = "apprentice_seniority_simplified"
_MIDPOINT = "apprenticeship_midpoint_allowances"


def test_engine_limitations_are_raised_by_their_code() -> None:
    """Each open engine limitation id is the one its code path records.

    A resolved one stays in the bundle as the record of what closed it;
    no code path records it any more.
    """
    by_status = {
        status: {lim.id for lim in load_engine_limitations() if lim.status is status}
        for status in LimitationStatus
    }
    assert by_status[LimitationStatus.OPEN] == set()
    assert by_status[LimitationStatus.AWAITING_PUBLICATION] == {
        PROVISIONAL_RULESET,
        PROVISIONAL_INPS_RULESET,
        PARENTAL_INCOME_LIMITATION,
    }
    assert by_status[LimitationStatus.RESOLVED] == {
        "sunday_holiday_ccnl_clause",
        "sickness_cumulation_window",
        "cassa_edile_net_without_work",
        "apprenticeship_pct_undeclared_components",
        "arrears_unused_deductions",
        "una_tantum_readings",
        "inps_minimum_base_exempt_category",
        "inps_minimum_extra_month",
        "dual_apprenticeship_contributions",
        "dual_final_settlement_hours",
        _MIDPOINT,
        _APPRENTICE_SENIORITY,
        "sickness_inps_daily_base",
        "parental_hourly_ccnl_rule",
        "notice_indemnity_tfr",
        "notice_indemnity_extra_months",
        "notice_indemnity_partial",
        "personal_withholding_same_kind",
        "extraordinary_leave_daily_base",
        "naspi_dismissal_exceptions",
        "sickness_agricultural_fixed_term_days",
        "tfr_compensation_apprentice_guarantee_fund",
        "maternity_daily_base",
        "paternity_daily_base",
        "gender_violence_daily_base",
        "parental_daily_base",
        "disability_permit_tfr",
        "notice_indemnity_day_measure",
        "mid_month_level_change",
        "parental_month_split",
        "parental_extra_month_share",
        "pension_extra_deduction_first_employed",
        "sickness_cumulation_equity",
    }
    assert by_status[LimitationStatus.UNSOURCED] == set()


def test_no_engine_path_names_a_resolved_limitation() -> None:
    """Engine path ids are literals or constants, not synthesized from data.

    Inspect all branches, including ones no bundled contract takes. The only
    permitted name collisions are a function export and an input validator.
    """
    src = Path(__file__).resolve().parents[5] / "src" / "italian_payroll_engine"
    resolved = {
        lim.id
        for lim in load_engine_limitations()
        if lim.status is LimitationStatus.RESOLVED
    }
    non_paths = {
        ("absence/insured/rules.py", '"maternity_daily_base",'),
        (
            "irpef/declaration/inputs.py",
            'for name in ("arrears_unused_deductions", "pay_above_ccnl"):',
        ),
    }
    files = sorted(src.rglob("*.py"))
    assert files
    found: list[str] = []
    for path in files:
        name = path.relative_to(src).as_posix()
        text = path.read_text(encoding="utf-8")
        lines = text.splitlines()
        found.extend(
            f"{name}:{node.lineno}: {node.value}"
            for node in ast.walk(ast.parse(text, filename=name))
            if isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and node.value in resolved
            and (name, lines[node.lineno - 1].strip()) not in non_paths
        )
    assert not found, "Resolved engine limitation ids in code:\n" + "\n".join(found)


def _has_midpoint(ccnl: CCNL) -> bool:
    return any(
        period.midpoint_to_destination
        for track in ccnl.apprenticeship
        if isinstance(track, ApprenticeshipUnderClassification)
        for period in track.periods
    )


def _has_level_seniority_for_apprentices(ccnl: CCNL) -> bool:
    increments = ccnl.parameters.seniority_increments
    levels = {
        *increments.amount_by_level,
        *(code for tier in increments.tiers for code in tier.amount_by_level),
        *(
            code
            for amounts in increments.amount_by_level_by_category.values()
            for code in amounts
        ),
    }
    return any(set(track.destination_levels) & levels for track in ccnl.apprenticeship)


def test_engine_limitation_rulesets_are_derived_from_data(
    ccnls: tuple[CCNL, ...],
) -> None:
    """The rulesets of an engine limitation are the CCNLs that can take its path."""
    rulesets = {lim.id: set(lim.rulesets) for lim in load_engine_limitations()}
    assert rulesets[_MIDPOINT] == {c.meta.ccnl_id for c in ccnls if _has_midpoint(c)}
    assert rulesets[_APPRENTICE_SENIORITY] == {
        c.meta.ccnl_id for c in ccnls if _has_level_seniority_for_apprentices(c)
    }


def _has_undeclared_reduction_flag(ccnl: CCNL) -> bool:
    codes = {
        track.reference_level or code
        for track in ccnl.apprenticeship
        if isinstance(track, ApprenticeshipPercentage)
        and track.name
        not in {dual.name.removesuffix("_hours") for dual in ccnl.dual_apprenticeship}
        for code in track.destination_levels
    }
    return any(
        not allowance.apprenticeship_pct_declared
        for code in codes
        for allowance in ccnl.level_by_code(code).fixed_allowances
    )


def test_every_percentage_track_declares_its_reductions(
    ccnls: tuple[CCNL, ...],
) -> None:
    """No percentage track can reduce an allowance whose flag is defaulted.

    The engine reduces such an allowance with the base salary; the data
    states, for each allowance of a percentage track, whether the CCNL does
    (the resolved engine limitation apprenticeship_pct_undeclared_components).
    """
    assert [c.meta.ccnl_id for c in ccnls if _has_undeclared_reduction_flag(c)] == []


def _apprentice_seniority_notes(ccnl: CCNL) -> list[LimitationStatus]:
    return [
        lim.status
        for lim in ccnl.limitations
        if lim.variant == APPRENTICE_SENIORITY_VARIANT
    ]


def test_unsourced_apprentice_seniority_is_an_open_limitation(
    ccnls: tuple[CCNL, ...],
) -> None:
    """A CCNL whose levels pay apprentices increments states the apprentice rule.

    With an apprentice amount, or the amounts of the level the apprentice
    is classified at, the rule is modelled; without either the engine pays
    none and the CCNL carries an open or declared residual limitation,
    which the chain records when the level pays matured increments.
    """
    for ccnl in ccnls:
        increments = ccnl.parameters.seniority_increments
        unsourced = (
            _has_level_seniority_for_apprentices(ccnl)
            and increments.apprentice_amount is None
            and not increments.apprentice_level_amount
        )
        holding = [s for s in _apprentice_seniority_notes(ccnl) if s in HOLDING]
        assert len(holding) == (1 if unsourced else 0), ccnl.meta.ccnl_id


def test_unsourced_midpoint_components_are_an_open_limitation(
    ccnls: tuple[CCNL, ...],
) -> None:
    """Only midpoints without a located basis carry a component limitation.

    Federterme's Art. 13 lett. g and Federlegno's signed 2016 clause with
    the 2026 split-pay table support their respective midpoint calculations.
    Other midpoint periods must retain an open limitation.
    """
    unsourced = {
        ccnl.meta.ccnl_id
        for ccnl in ccnls
        for lim in ccnl.limitations
        if lim.variant == MIDPOINT_VARIANT and lim.status is LimitationStatus.OPEN
    }
    midpoint = {c.meta.ccnl_id for c in ccnls if _has_midpoint(c)}
    assert unsourced == midpoint - {
        "aziende-termali-federterme",
        "legno-arredamento-federlegno",
    }
    federlegno = next(
        c for c in ccnls if c.meta.ccnl_id == "legno-arredamento-federlegno"
    )
    pages = {
        track.name: track.provenance.location.page
        for track in federlegno.apprenticeship
        if track.provenance is not None and track.provenance.location is not None
    }
    assert len(pages) == len(federlegno.apprenticeship)
    # The percentages of the diploma track are their own clause, art. 17 p. 40.
    assert pages.pop("qualifica_diploma") == "40"
    assert set(pages.values()) == {"35"}


def test_the_cumulation_window_covers_the_per_episode_ccnls(
    ccnls: tuple[CCNL, ...],
) -> None:
    """No bundled CCNL counts one episode only: the window limitation is resolved.

    A CCNL with a cumulation, or with a comporto over the calendar year or
    over windows, counts the sickness of several episodes and never takes
    its path; nor does one whose comporto is of each illness (ABI).
    """
    limitations = {lim.id: lim for lim in load_engine_limitations()}
    window = limitations["sickness_cumulation_window"]
    equity = limitations["sickness_cumulation_equity"]
    per_episode = {
        ccnl.meta.ccnl_id
        for ccnl in ccnls
        if ccnl.work_rules is not None
        and (rules := ccnl.work_rules.sickness_rules) is not None
        and rules.cumulation is None
        and not rules.comporto_calendar_year
        and not rules.comporto_windows
    }
    by_equity = {
        ccnl.meta.ccnl_id
        for ccnl in ccnls
        if ccnl.work_rules is not None
        and (rules := ccnl.work_rules.sickness_rules) is not None
        and rules.comporto_by_equity
    }
    per_illness = {
        ccnl.meta.ccnl_id
        for ccnl in ccnls
        if ccnl.work_rules is not None
        and (rules := ccnl.work_rules.sickness_rules) is not None
        and rules.comporto_per_illness
    }
    assert per_illness == {"bancari-abi"}
    assert per_episode - by_equity - per_illness == set()
    assert window.status is LimitationStatus.RESOLVED
    assert set(equity.rulesets) == by_equity
