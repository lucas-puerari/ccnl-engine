"""Catalog use cases: list the contracts of a repository and inspect a ruleset.

Each answers before any payroll run: which contracts exist, and how far the
ruleset of one of them is cleared.  The readiness reported here is the one a
run of the same CCNL reports in ``result.rulesets``: both are built by
:func:`~italian_payroll_engine.catalog.models.ccnl_ruleset_assurance`.  Every use case
reads the injected repository, never the bundle directly.
"""

from __future__ import annotations

from contextlib import suppress
from typing import TYPE_CHECKING

from italian_payroll_engine.catalog.family.services import of_family
from italian_payroll_engine.catalog.level.models import LevelSummary
from italian_payroll_engine.catalog.level.rules import competence_day, level_in_force
from italian_payroll_engine.catalog.loaders import SLUG, resolve_contract
from italian_payroll_engine.catalog.models import ccnl_ruleset_assurance
from italian_payroll_engine.compensation.ladder.rules import levels_for
from italian_payroll_engine.errors import DataIntegrityError, UnknownCcnlError
from italian_payroll_engine.validators import require_str

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.catalog.loaders import ContractSummary
    from italian_payroll_engine.period.ports import KnowledgeRepository
    from italian_payroll_engine.provenance.ruleset.assurance.models import (
        RulesetAssurance,
    )
    from italian_payroll_engine.run.types import PeriodId

__all__ = ["inspect_ruleset", "list_contracts", "list_levels", "resolve_ccnl"]


def list_contracts(
    repo: KnowledgeRepository, *, family: str | None = None
) -> tuple[ContractSummary, ...]:
    """Return the summary of every contract of *repo*, sorted by ``ccnl_id``.

    Args:
        repo: Repository the contracts are listed from.
        family: When given, only the contracts of this contract family; an
            id the catalog does not hold raises
            :class:`~italian_payroll_engine.errors.InvalidInputError`.

    Returns:
        One summary per CCNL of the repository, with its readiness tier.
    """
    return of_family(repo.load_contracts(), family)


def resolve_ccnl(repo: KnowledgeRepository, ccnl_id: str) -> CCNL:
    """Load the CCNL named by *ccnl_id* from *repo*.

    A slug is loaded directly, without listing the repository; a CNEL code
    is resolved to its slug through the contracts of *repo*.

    Args:
        repo: Repository the CCNL is loaded from.
        ccnl_id: Slug (e.g. ``"metalmeccanico-federmeccanica"``) or CNEL
            code (e.g. ``"E042"``) of a CCNL of *repo*.

    Returns:
        The CCNL.

    An id that names no CCNL of *repo*, or a CNEL code shared by several of
    them, raises :class:`~italian_payroll_engine.errors.UnknownCcnlError` with similar
    identifiers as suggestions.
    """
    require_str(ccnl_id, "ccnl_id", feature="catalog")
    if SLUG.fullmatch(ccnl_id):
        with suppress(UnknownCcnlError):
            return repo.load_ccnl(ccnl_id)
    summary = resolve_contract(repo.load_contracts(), ccnl_id)
    return repo.load_ccnl(summary.ccnl_id)


def inspect_ruleset(repo: KnowledgeRepository, ccnl_id: str) -> RulesetAssurance:
    """Return the assurance of the ruleset of one CCNL.

    Args:
        repo: Repository the CCNL is loaded from, integrity checked.
        ccnl_id: Slug (e.g. ``"metalmeccanico-federmeccanica"``) or CNEL
            code of a CCNL of *repo*.

    Returns:
        Identity, hash and readiness of the CCNL ruleset.

    Raises:
        DataIntegrityError: When the CCNL records no ruleset identity.
    """
    ccnl = resolve_ccnl(repo, ccnl_id)
    assurance = ccnl_ruleset_assurance(ccnl)
    if assurance is None:
        msg = f"CCNL {ccnl.meta.ccnl_id!r} records no ruleset identity"
        raise DataIntegrityError(
            msg, remediation="add the ruleset block to the CCNL data file"
        )
    return assurance


def list_levels(
    repo: KnowledgeRepository,
    ccnl_id: str,
    *,
    period: PeriodId | None = None,
    subsector: str | None = None,
) -> tuple[LevelSummary, ...]:
    """Return the levels of one sector: the ordinary ladder, then any other, by rank.

    Args:
        repo: Repository the CCNL is loaded from, integrity checked.
        ccnl_id: Slug or CNEL code of a CCNL of *repo*.
        subsector: Employer sub-sector whose classification is listed; when
            omitted, only the ordinary classification is listed.
        period: When given, only the levels a run of this competence period
            may pay, by the rule the payslip applies
            (:func:`~italian_payroll_engine.catalog.level.rules.level_in_force`);
            ``None`` lists every level, the ceased ones included, for the
            replay of past periods.

    Returns:
        One summary per selectable level, its code as ``Employment.level_code``
        takes it, with the day it ceases.
    """
    ccnl = resolve_ccnl(repo, ccnl_id)
    levels = sorted(
        (
            lv
            for lv in levels_for(ccnl.levels, subsector)
            if subsector not in lv.absent_subsectors
        ),
        key=lambda level: (level.ladder or "", level.order),
    )
    if period is not None:
        competence = competence_day(period)
        levels = [level for level in levels if level_in_force(level, competence)]
    tracks = ccnl.apprenticeship
    return tuple(
        LevelSummary(
            code=level.code,
            description=level.description,
            category=level.category,
            valid_until=level.valid_until,
            apprenticeship_tracks=tuple(
                t.name for t in tracks if level.code in t.destination_levels
            ),
            ladder=level.ladder,
            named_tracks=tuple(
                t.name
                for t in tracks
                if level.code in t.destination_levels
                and getattr(t, "named_only", False)
            ),
        )
        for level in levels
    )
