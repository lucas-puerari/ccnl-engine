"""The time-supplement bands of the sub-sector and category of the run.

Some CCNL set their overtime, night and holiday premiums by industry and
category: Alimentari art. 31 prints a table for each sub-sector (vini,
bevande, conserve vegetali...) with the operai apart from the intermedi
and the impiegati.  A band naming sub-sectors applies only to an employer
of one of them (``EmployerProfile.subsector``), a band naming categories
only to a worker of one of them.  When the employer does not state the
sub-sector, the run is priced with the first sub-sector the bands name (the
first table of the CCNL) and names the missing fact.  The supplement bands
of ordinary night, holiday and shift hours follow the same rule.

The levels follow the sub-sector too: a level with ``Level.subsectors``
exists only for an employer of one of them, and a run keeps only the levels
of the stated sub-sector and of every sub-sector (``levels_for``).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.compensation.ladder.rules import levels_for
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.working_time.overlap import rules as overlap
from ccnl_engine.working_time.subsector.accrual.rules import hourly_leave, ratei_update
from ccnl_engine.working_time.subsector.bands import band_applies, stated_subsector
from ccnl_engine.working_time.subsector.validators import check_subsector

if TYPE_CHECKING:
    from ccnl_engine.agreement.coverage.models import CCNLWorkRules
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.employment.category.models import WorkerCategory
    from ccnl_engine.working_time.models import OvertimeBand
    from ccnl_engine.working_time.subsector.models import SubsectorRules
    from ccnl_engine.working_time.supplement.models import SupplementBand

__all__ = ["subsectors_of", "with_subsector"]


def subsectors_of(ccnl: CCNL) -> frozenset[str]:
    """Return the sub-sectors the rules of ``ccnl`` name.

    Returns:
        Every sub-sector code of the overtime and supplement bands, of the
        week absorptions, yearly and extra hours of the permits, of the travel
        allowance, of the contractual funds, of the una tantum and of the
        pay tables and sub-sector levels, empty when none names one.
    """
    rules = ccnl.work_rules
    named = set() if rules is None else _work_subsectors(rules)
    named.update(getattr(ccnl.parameters.loyalty_premium, "subsectors", ()))
    for una in ccnl.parameters.una_tantum:
        named.update(una.subsectors, una.excluded_subsectors)
        for installment in una.installments:
            named.update(installment.subsector_amounts)
    for fund in ccnl.parameters.health_funds:
        named.update(
            fund.subsectors, fund.excluded_subsectors, fund.reduced_pattern_subsectors
        )
    tables = {
        code
        for level in ccnl.levels
        for code in (*level.base_salary_by_subsector, *level.subsectors)
    }
    return frozenset(named | tables)


def _work_subsectors(rules: CCNLWorkRules) -> set[str]:
    """Return the sub-sectors the work rules name.

    Returns:
        The codes of the time bands, the permits, the sub-sector rules and
        the travel allowance, its own and those it is replaced for.
    """
    supplements = rules.time_supplements
    bands: tuple[OvertimeBand | SupplementBand, ...] = (
        ()
        if supplements is None
        else (*supplements.overtime_bands, *supplements.supplement_bands)
    )
    leave = rules.leave_rules
    named = {code for band in bands for code in band.subsectors}
    for permit in () if leave is None else leave.permits:
        named.update(c for hours in permit.week_absorption for c in hours.subsectors)
        named.update(c for hours in permit.annual_hours for c in hours.subsectors)
        for extra in permit.extra_hours:
            named.update(extra.subsectors, extra.excluded_subsectors)
    named.update(rules.subsector_rules)
    travel = rules.travel_allowance
    named.update(() if travel is None else (*travel.subsectors, *travel.by_subsector))
    return named


def with_subsector(
    ccnl: CCNL,
    subsector: str | None,
    category: WorkerCategory | None,
    *,
    level_code: str | None = None,
) -> tuple[CCNL, bool]:
    """Return the CCNL with the overtime bands and levels of the run only.

    Args:
        ccnl: The CCNL of the run.
        subsector: ``EmployerProfile.subsector``.
        category: Category of the worker, ``None`` when not known: no band
            for some categories then stays, and the run asks for the category
            (:mod:`~ccnl_engine.working_time.category.services`).
        level_code: ``Employment.level_code``, checked against the
            sub-sectors its level exists in; ``None`` skips the check.

    Returns:
        The CCNL, unchanged when no band names a sub-sector or a category,
        and whether the sub-sector is not stated, the run then priced with the
        first one the bands name; a CCNL with bands of no sub-sector has a main
        sector, which a run stating none belongs to.

    A sub-sector the CCNL does not hold and a level of others are refused.
    """
    known = subsectors_of(ccnl)
    check_subsector(ccnl.meta, subsector, known)
    _check_level(ccnl, subsector, level_code)
    ccnl = _with_sector_rules(_with_levels(ccnl, subsector), subsector, category)
    rules = ccnl.work_rules
    supplements = None if rules is None else rules.time_supplements
    bands: tuple[OvertimeBand | SupplementBand, ...] = (
        ()
        if supplements is None
        else (*supplements.overtime_bands, *supplements.supplement_bands)
    )
    if (
        rules is None
        or supplements is None
        or not any(b.subsectors or b.categories for b in bands)
    ):
        return ccnl, False
    stated, main = stated_subsector(bands, subsector)
    sector_rule = rules.subsector_rules.get(stated or "")
    hourly_update: dict[str, object] = {}
    if sector_rule is not None and sector_rule.hourly_minimum_by_level:
        hourly_update = {
            "hourly_minimum_by_level": sector_rule.hourly_minimum_by_level,
            "hourly_base_provenance": sector_rule.hourly_minimum_provenance,
        }
    overtime = tuple(
        b for b in supplements.overtime_bands if band_applies(b, stated, category)
    )
    ordinary = tuple(
        b for b in supplements.supplement_bands if band_applies(b, stated, category)
    )
    supplements = supplements.model_copy(
        update={
            **hourly_update,
            "overtime_bands": overlap.remaining(overtime, overlap.overtime_terms),
            "supplement_bands": overlap.remaining(ordinary, overlap.supplement_terms),
        }
    )
    work = rules.model_copy(update={"time_supplements": supplements})
    unknown = bool(known) and not subsector and not main
    return ccnl.model_copy(update={"work_rules": work}), unknown


def _check_level(ccnl: CCNL, subsector: str | None, level_code: str | None) -> None:
    """Raise when the level of the run exists only for other sub-sectors.

    A level the stated sub-sector's table does not print
    (``Level.absent_subsectors``) is rejected too.

    Raises:
        InvalidInputError: On ``EmployerProfile.subsector`` when no
            sub-sector is stated, on ``Employment.level_code`` when another is.
    """
    level = next((lv for lv in ccnl.levels if lv.code == level_code), None)
    if level is not None and subsector in level.absent_subsectors:
        msg = f"level {level.code!r} of {ccnl.meta.ccnl_id} is not in the table "
        msg += f"of the sub-sector {subsector!r}"
        raise InvalidInputError(
            msg, field="Employment.level_code", feature="employer_facts"
        )
    if level is None or not level.subsectors or subsector in level.subsectors:
        return
    only = f"level {level.code!r} of {ccnl.meta.ccnl_id} exists only for the "
    only += f"sub-sectors {list(level.subsectors)}"
    if subsector is None:
        msg = f"{only}: state EmployerProfile.subsector"
        field = "EmployerProfile.subsector"
    else:
        msg = f"{only}, not for {subsector!r}"
        field = "Employment.level_code"
    raise InvalidInputError(msg, field=field, feature="employer_facts")


def _with_levels(ccnl: CCNL, subsector: str | None) -> CCNL:
    """Return the CCNL with the levels and base salary of the sub-sector.

    A level of other sub-sectors is dropped; a level whose
    ``base_salary_by_subsector`` names the stated sub-sector is paid that
    table (Pubblici esercizi art. 162: the paga base of the aziende minori);
    without a stated sub-sector the levels keep their own table.

    Returns:
        The CCNL, unchanged when no level depends on the sub-sector.
    """
    if not any(
        level.subsectors or subsector in level.base_salary_by_subsector
        for level in ccnl.levels
    ):
        return ccnl
    levels = tuple(
        level.model_copy(
            update={"base_salary": level.base_salary_by_subsector[subsector]}
        )
        if subsector is not None and subsector in level.base_salary_by_subsector
        else level
        for level in levels_for(ccnl.levels, subsector)
    )
    return ccnl.model_copy(update={"levels": levels})


def _with_sector_rules(
    ccnl: CCNL, subsector: str | None, category: WorkerCategory | None
) -> CCNL:
    """Return the CCNL with the seniority, apprenticeship and rules of the sub-sector.

    Tessile-moda artigianato art. 67-68: own increments and apprenticeship
    tables replace the CCNL's, the track of every sector kept; Vetro art. 28:
    the lampade e display quadri and impiegati take their own daily quota
    (``absence_rules_by_category``).

    Returns:
        The CCNL, unchanged when neither depends on the sub-sector.
    """
    parameters = ccnl.parameters
    own = parameters.seniority_increments_by_subsector.get(subsector or "")
    named = [t for t in ccnl.apprenticeship if subsector in t.subsectors]
    plain = [t for t in ccnl.apprenticeship if not t.subsectors]
    everywhere = [t for t in plain if getattr(t, "named_only", False)]
    tracks = tuple([*named, *everywhere] if named else plain)
    work = ccnl.work_rules
    rules = None if work is None else work.subsector_rules.get(subsector or "")
    if own is None and rules is None and tracks == ccnl.apprenticeship:
        return ccnl
    changed: dict[str, object] = {}
    if own is not None:
        changed["seniority_increments"] = own
    if rules is not None and category in rules.hourly_divisor_by_category:
        changed["hourly_divisor"] = rules.hourly_divisor_by_category[category]
    if rules is not None and rules.additional_months is not None:
        changed["additional_months"] = rules.additional_months
    if rules is not None:
        changed.update(ratei_update(parameters.accrual_rule, rules.accrual_by_hour))
    update: dict[str, object] = {
        "apprenticeship": tracks,
        "parameters": parameters.model_copy(update=changed),
    }
    if work is not None and rules is not None:
        update["work_rules"] = _own_work_rules(work, rules, category)
        update["entry_pay"] = rules.entry_pay_beside(ccnl.entry_pay)
    return ccnl.model_copy(update=update)


def _own_work_rules(
    work: CCNLWorkRules, rules: SubsectorRules, category: WorkerCategory | None
) -> CCNLWorkRules:
    """Return the work rules with those the sub-sector sets in their place.

    Returns:
        ``work`` with the rules set, absence of ``category`` and leave included.
    """
    absence = rules.absence_rules_by_category.get(category) if category else None
    leave = work.leave_rules
    flex = rules.leave_flexibility
    if flex is not None and leave is not None:
        leave = leave.model_copy(update={"flexibility": flex})
    leave = hourly_leave(leave, rules.accrual_by_hour)
    own = {
        "sickness_rules": rules.sickness_rules,
        "sickness_rules_by_category": rules.sickness_rules_by_category or None,
        "injury_rules_by_category": rules.injury_rules_by_category or None,
        "sunday_holidays": rules.sunday_holidays,
        "travel_allowance": rules.travel_allowance,
        "time_supplements": rules.time_supplements,
        "notice": rules.notice,
        "standby_rules": rules.standby_rules,
        "crew_cover": rules.crew_cover,
        "monthly_extra_months": rules.monthly_extra_months,
        "commission_pay": rules.commission_pay,
        "commission_guarantee": rules.commission_guarantee,
        "absence_rules": absence,
        "absence_rules_by_category": {} if absence else None,
        "leave_rules": leave,
    }
    update: dict[str, object] = {k: v for k, v in own.items() if v is not None}
    if rules.sickness_rules is not None:
        update["legacy_section_sickness_rules"] = None
    if rules.injury_rules is not None and work.insured_absence is not None:
        update["insured_absence"] = work.insured_absence.model_copy(
            update={"injury": rules.injury_rules, "legacy_section_injury": None}
        )
    return work.model_copy(update=update)
