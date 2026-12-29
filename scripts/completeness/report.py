"""Report how complete the model of every CCNL is, apart from its readiness.

A CCNL is complete when its census lists its requirements and nothing the
model owes it is open: no requirement row still open, no weak payable rule
(``assumed`` or ``missing``) it reads, no open limitation with a monetary
impact, none whose fact has no input (``outside_input``), and no capability
the engine leaves to the caller or does not compute
(:mod:`scripts.completeness.accepted` lists the ones that are not gaps).
Readiness, the review of the sources, and the comparison with real
payslips are separate axes, with one bound: a verified CCNL must be
complete (or complete except declared residuals), and ``--check`` fails one
that is not.  The report never derives a readiness from completeness.

A requirement row is open when it is seeded (carried over from a limitation
or a weak rule, not yet read from the text), when its rule is ``absent`` or
``unverified``, when an implemented row names no scenario, or when a
limitation it links is still open or a rule it links is still weak.  A
scenario, a limitation or a rule a row names and the bundle does not hold
is a census error: a test node id pytest does not collect exactly, or a
reference case link to a case of another CCNL, of another variant or
without the output it verifies (:mod:`scripts.completeness.scenarios`).

Usage::

    uv run python scripts/completeness/report.py           # write the page
    uv run python scripts/completeness/report.py --check   # fail on drift
    uv run python scripts/completeness/report.py --strict  # fail if incomplete

``--strict`` fails while any CCNL has open work: it is the gate of model
completeness, not of every pull request.  A CCNL left only with declared
residuals (texts not published or not signed) has no open work and does
not fail it.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from italian_payroll_engine.agreement.census.loaders import load_census
from italian_payroll_engine.agreement.census.models import RuleState
from italian_payroll_engine.agreement.types import NoteKind
from italian_payroll_engine.agreement.validity.models import (
    ValidityWindow,
    model_window,
)
from italian_payroll_engine.capability.loaders import load_capability_catalog
from italian_payroll_engine.capability.registry.models import CapabilityImplementation
from italian_payroll_engine.capability.support.services import ccnl_capabilities
from italian_payroll_engine.catalog.loaders import list_contracts, load_ccnl
from italian_payroll_engine.limitation.loaders import load_engine_limitations
from italian_payroll_engine.limitation.models import LimitationStatus, ModelLimitation
from italian_payroll_engine.limitation.scope.models import LimitationTrigger
from italian_payroll_engine.sector.raw.loaders import supported_tax_years
from scripts.completeness import scenarios
from scripts.completeness.accepted import BY_DESIGN, RULE_BACKED, accepted
from scripts.completeness.survey import load_survey, survey_gaps
from scripts.documentation.workers.rules import by_workers
from scripts.provenance.rules import CLEARED, PayableRule, inventory

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from italian_payroll_engine.agreement.census.models import Census, Requirement
    from italian_payroll_engine.agreement.facade import CCNL

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "docs" / "trust" / "completeness.md"
SURVEY_BASELINE = ROOT / "scripts" / "completeness" / "survey-baseline.json"
MANIFEST = ROOT / "src" / "italian_payroll_engine" / "knowledge" / "manifest.json"
WEAK = frozenset({"assumed", "missing"})
#: Implementations that leave an amount to the caller or do not compute it.
NOT_NATIVE = frozenset({
    CapabilityImplementation.CALLER_SUPPLIED,
    CapabilityImplementation.PARTIAL,
    CapabilityImplementation.UNSUPPORTED,
})


@dataclass(frozen=True)
class Weakness:
    """The weak payable rules of the bundle, by the CCNLs that read them.

    Attributes:
        ids: Every weak rule as ``<file>#<path>``.
        by_ccnl: Weak rules of each CCNL file, by slug.
        by_sector: Weak rules of the yearly INPS and sector files, by
            INPS sector.
        common: Weak rules of the files every CCNL reads.
        by_family: Weak rules of the provincial tables, by the territorial
            family of the CCNLs that read them.
    """

    ids: frozenset[str]
    by_ccnl: Mapping[str, int]
    by_sector: Mapping[str, int]
    common: int
    by_family: Mapping[str, int] = field(default_factory=dict)


def rule_id(rule: PayableRule) -> str:
    """Return the id a census row links a payable rule by.

    Returns:
        ``<file>#<path>``.
    """
    return f"{rule.file}#{rule.path}"


def covered_rules(limitations: Iterable[ModelLimitation]) -> frozenset[str]:
    """Return the payable rules whose missing source a declared residual covers.

    A clause the signed text does not hold (the fraction of a month of the
    ratei where the CCNL is silent) is a residual of the CCNL, not a weak
    rule: the runs it decides stay not payable, the work is not open.

    Returns:
        The ``<file>#<path>`` ids the unsourced limitations cover.
    """
    return frozenset(
        rule
        for lim in limitations
        if lim.status is LimitationStatus.UNSOURCED
        for rule in lim.covers
    )


def weakness(
    rules: Iterable[PayableRule], pending: frozenset[str] = frozenset()
) -> Weakness:
    """Return the weak rules of *rules*, split by the CCNLs that read them.

    The rules of a *pending* resource, whose sources are not published
    yet, are future data: they are not weak rules of the window.

    Returns:
        The weak rules by CCNL, by INPS sector and common to every CCNL.
    """
    weak = [rule for rule in rules if rule.status in WEAK and rule.file not in pending]
    by_ccnl: Counter[str] = Counter()
    by_sector: Counter[str] = Counter()
    by_family: Counter[str] = Counter()
    common = 0
    for rule in weak:
        parts = Path(rule.file).with_suffix("").parts
        if parts[0] == "agreement":
            by_ccnl[parts[-1]] += 1
        elif parts[0] in {"contribution", "sector"}:
            by_sector[parts[-1]] += 1
        elif parts[0] == "territorial":
            by_family[parts[1]] += 1
        else:
            common += 1
    ids = frozenset(map(rule_id, weak))
    return Weakness(ids, by_ccnl, by_sector, common, by_family)


@dataclass(frozen=True)
class CcnlCompleteness:
    """How complete the model of one CCNL is.

    Attributes:
        ccnl_id: Slug of the CCNL.
        family: Its contract family.
        readiness: Its readiness tier, shown apart, never used.
        census_rows: Requirement rows of its census, ``None`` without one.
        open_rows: Ids of the rows still open.
        census_errors: Scenarios, limitations or rules the census names
            and the bundle does not hold.
        weak_rules: Weak rules of the CCNL file.
        shared_weak_rules: Weak rules of the shared files the CCNL reads.
        limitations: Open limitations with a monetary impact that a run
            can meet.
        outside_input: Open limitations whose fact has no input.
        capabilities: Capabilities left to the caller, partial or not
            computed for the CCNL.
        window_gaps: Parts of the declared window the pay tables of the
            CCNL do not cover.
        renewal_due: End of the contract validity when it falls inside
            the declared window: the tables after it are future data, not
            a gap.
        residuals: Declared residuals (``unsourced`` limitations with a
            monetary impact): no source and no statutory default exists
            after a documented search. Not open work, but they keep the
            CCNL from being complete.
        awaiting: Limitations whose source is due by a known date
            (``awaiting_publication``): future data, not open work, until
            that date; the runs they concern stay not payable.
    """

    ccnl_id: str
    family: str
    readiness: str
    census_rows: int | None
    open_rows: tuple[str, ...]
    census_errors: tuple[str, ...]
    weak_rules: int
    shared_weak_rules: int
    limitations: tuple[str, ...]
    outside_input: tuple[str, ...]
    capabilities: tuple[str, ...]
    survey_errors: tuple[str, ...] = ()
    window_gaps: tuple[str, ...] = ()
    renewal_due: date | None = None
    residuals: tuple[str, ...] = ()
    awaiting: tuple[str, ...] = ()

    @property
    def gaps(self) -> tuple[str, ...]:
        """Every reason the CCNL is not complete, empty when it is."""
        found = [
            *self.window_gaps,
            "censimento mancante" if self.census_rows is None else "",
            _count("requisito aperto", len(self.open_rows), "requisiti aperti"),
            *self.survey_errors,
            _count(
                "errore del censimento",
                len(self.census_errors),
                "errori del censimento",
            ),
            _count("regola debole", self.weak_rules, "regole deboli"),
            _count(
                "regola condivisa debole",
                self.shared_weak_rules,
                "regole condivise deboli",
            ),
            _count("limite economico", len(self.limitations), "limiti economici"),
            _count(
                "limite `outside_input`",
                len(self.outside_input),
                "limiti `outside_input`",
            ),
            _count(
                "funzione non nativa", len(self.capabilities), "funzioni non native"
            ),
        ]
        return tuple(gap for gap in found if gap)

    @property
    def complete(self) -> bool:
        """Whether nothing the model owes the CCNL is open or residual."""
        return not self.gaps and not self.residuals

    @property
    def complete_except_residuals(self) -> bool:
        """Whether only declared residuals are left: no open work."""
        return not self.gaps and bool(self.residuals)

    @property
    def status(self) -> str:
        """The Gaps cell of the page."""
        if self.complete:
            if self.awaiting:
                waiting = _count("limite", len(self.awaiting), "limiti")
                return f"completo; {waiting} in attesa di pubblicazione"
            return "completo"
        residual = _count(
            "residuo dichiarato", len(self.residuals), "residui dichiarati"
        )
        if not self.gaps:
            return f"completo salvo {residual}"
        waiting = (
            f"{_count('limite', len(self.awaiting), 'limiti')} "
            "in attesa di pubblicazione"
            if self.awaiting
            else ""
        )
        return "; ".join(part for part in (*self.gaps, residual, waiting) if part)


@dataclass(frozen=True)
class Window:
    """The declared window: every day a supported tax year holds.

    Attributes:
        first_day: 1 January of the first supported year.
        last_day: 31 December of the last one.
    """

    first_day: date
    last_day: date

    @classmethod
    def of(cls, years: Iterable[int], in_force_from: date | None = None) -> Window:
        """Return the window of the supported tax *years*.

        Args:
            years: The supported tax years.
            in_force_from: First day a CCNL that created its category is
                paid, which starts the window when later.

        Returns:
            The window from the first to the last year, both included.
        """
        ordered = sorted(years)
        first = date(ordered[0], 1, 1)
        if in_force_from is not None and in_force_from > first:
            first = in_force_from
        return cls(first, date(ordered[-1], 12, 31))


def window_gaps(data: ValidityWindow | None, window: Window) -> tuple[str, ...]:
    """Return the parts of *window* the pay tables of a CCNL do not cover.

    Returns:
        Italian gap labels for missing tables or uncovered start/end dates;
        empty when *data* covers the window.
    """
    if data is None:
        return ("tabelle retributive mancanti",)
    found = []
    if data.first_day > window.first_day:
        found.append(f"tabelle dal {data.first_day}")
    if data.last_day is not None and data.last_day < window.last_day:
        found.append(f"tabelle fino al {data.last_day}")
    return tuple(found)


def renewal_due(ccnl: CCNL, window: Window) -> date | None:
    """Return the end of the contract validity when it falls in *window*.

    Returns:
        The last day of validity, ``None`` when it is unknown or later.
    """
    validity = ccnl.meta.validity
    end = None if validity is None else validity.valid_until
    return end if end is not None and end < window.last_day else None


def pending_data(manifest: Path = MANIFEST) -> tuple[str, ...]:
    """Return the yearly resources whose sources are not published yet.

    A resource of a year whose source type is ``estimated`` carries the
    values of the year before: future data, registered apart from the gaps.

    Returns:
        Their paths, sorted.
    """
    resources = json.loads(manifest.read_text("utf-8"))["resources"]
    return tuple(
        sorted(
            r["path"]
            for r in resources
            if r["year"] is not None and r.get("source_type") == "estimated"
        )
    )


def _today() -> date:
    """Return the current day.

    Returns:
        Today in Italy, the jurisdiction of the publications awaited.
    """
    return datetime.now(ZoneInfo("Europe/Rome")).date()


def _count(what: str, n: int, plural: str = "") -> str:
    """Return a count of *what*.

    Returns:
        ``"<n> <what>"``, pluralised, or ``""`` for zero.
    """
    if not n:
        return ""
    return f"{n} {what if n == 1 else plural or what + 's'}"


def _blocking(limitation: ModelLimitation, today: date) -> bool:
    return still_open(limitation, today) and limitation.blocks


def _residual(limitation: ModelLimitation) -> bool:
    return limitation.status is LimitationStatus.UNSOURCED and limitation.blocks


def ccnl_residuals(ccnl: CCNL, engine: Iterable[ModelLimitation]) -> tuple[str, ...]:
    """Return the declared residuals of *ccnl*: its own and the engine ones.

    Returns:
        The ids of its unsourced limitations with a monetary impact.
    """
    ccnl_id = ccnl.meta.ccnl_id
    own = (lim.id for lim in ccnl.limitations if _residual(lim))
    shared = (lim.id for lim in engine if _residual(lim) and ccnl_id in lim.rulesets)
    return (*own, *shared)


def ccnl_awaiting(
    ccnl: CCNL, engine: Iterable[ModelLimitation], today: date | None = None
) -> tuple[str, ...]:
    """Return the limitations of *ccnl* awaiting a publication not yet due.

    Returns:
        The ids of its own and of the engine ones that list it.
    """
    day = today or _today()
    ccnl_id = ccnl.meta.ccnl_id
    own = [lim.id for lim in ccnl.limitations if lim.awaited_on(day)]
    shared = [
        lim.id for lim in engine if lim.awaited_on(day) and ccnl_id in lim.rulesets
    ]
    return (*own, *shared)


def before_window(limitation: ModelLimitation) -> bool:
    """Whether *limitation* concerns only days before the declared window.

    The engine refuses a run of a tax year the bundle has no tables for, so
    a limitation whose scope ends by 1 January of the first supported year
    concerns no run it computes (an una tantum paid in 2024).

    Returns:
        ``True`` when its ``effective_until`` is on or before that day.
    """
    until = limitation.applies_when.effective_until
    return until is not None and until <= date(min(supported_tax_years()), 1, 1)


def still_open(limitation: ModelLimitation, today: date) -> bool:
    """Whether *limitation* is open work on *today*: open, or overdue.

    Returns:
        ``True`` for an open limitation, and for an awaiting one past its
        ``expected_by``; ``False`` for one before the declared window.
    """
    if before_window(limitation):
        return False
    status = limitation.status
    overdue = (
        status is LimitationStatus.AWAITING_PUBLICATION
        and not limitation.awaited_on(today)
    )
    return status is LimitationStatus.OPEN or overdue


def ccnl_limitations(
    ccnl: CCNL, engine: Iterable[ModelLimitation], today: date | None = None
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Return the open monetary limitations of *ccnl*, by whether a run meets them.

    The limitations the CCNL declares and the engine ones that list it,
    except those awaiting a publication not yet due: future data, not a gap.

    Returns:
        The ids a run can meet and the ids whose fact has no input.
    """
    day = today or _today()
    ccnl_id = ccnl.meta.ccnl_id
    own = (lim for lim in ccnl.limitations if _blocking(lim, day))
    shared = (lim for lim in engine if _blocking(lim, day) and ccnl_id in lim.rulesets)
    met: list[str] = []
    outside: list[str] = []
    for limitation in (*own, *shared):
        trigger = limitation.applies_when.trigger
        (outside if trigger is LimitationTrigger.OUTSIDE_INPUT else met).append(
            limitation.id
        )
    return tuple(met), tuple(outside)


def _lowered_apart(feature: str, ccnl: CCNL, today: date) -> bool:
    """Whether only limitations the report lists apart lower *feature*.

    Returns:
        ``True`` when no ``missing`` note names it and every limitation of
        *ccnl* that blocks it awaits a publication not yet due, is a
        declared residual or concerns only days before the window: counted
        there, or no run, not as a non-native capability.
    """
    if any(
        note.kind is NoteKind.MISSING and note.capability == feature
        for note in ccnl.coverage.notes
    ):
        return False
    blocking = [
        lim for lim in ccnl.limitations if lim.capability == feature and lim.blocks
    ]
    return bool(blocking) and all(
        lim.awaited_on(today)
        or lim.status is LimitationStatus.UNSOURCED
        or before_window(lim)
        for lim in blocking
    )


def non_native(
    ccnl: CCNL, years: Iterable[int], today: date | None = None
) -> tuple[str, ...]:
    """Return the capabilities the engine does not compute natively for *ccnl*.

    A capability the CCNL lowers only by limitations awaiting a publication
    or by declared residuals keeps the implementation of the catalog: they
    are listed apart, not counted twice as a gap.

    Returns:
        Capability names, sorted, over every supported year.
    """
    day = today or _today()
    found: set[str] = set()
    for year in years:
        catalog = load_capability_catalog(year)
        base = {entry.feature: entry.implementation for entry in catalog.capabilities}
        for row in ccnl_capabilities(catalog, ccnl):
            implementation = row.implementation
            if row.limited_by_ccnl and _lowered_apart(row.feature, ccnl, day):
                implementation = base[row.feature]
            if implementation in NOT_NATIVE and not accepted(row.feature, ccnl):
                found.add(row.feature)
    return tuple(sorted(found))


@dataclass(frozen=True)
class Evidence:
    """What the census rows are checked against.

    Attributes:
        weakness: The weak rules of the bundle.
        rules: Every payable rule id of the bundle.
        limitations: Every limitation id, of the CCNLs and of the engine.
        open_limitations: The ids of the limitations still open.
        collected: The pytest node ids collected from the test files the
            censuses name (:func:`scripts.completeness.scenarios.collect`).
    """

    weakness: Weakness
    rules: frozenset[str]
    limitations: frozenset[str]
    open_limitations: frozenset[str]
    collected: frozenset[str]


def row_open(row: Requirement, evidence: Evidence) -> bool:
    """Return whether the work of a census row is still open.

    Returns:
        ``True`` for a seeded row, an open state, an implemented row
        without scenario, or a row whose limitation or rule is still open.
    """
    links = row.links
    return any((
        row.open,
        row.state is RuleState.IMPLEMENTED and not row.scenarios,
        bool(evidence.open_limitations.intersection(links.limitations)),
        bool(evidence.weakness.ids.intersection(links.rules)),
    ))


def scenario_errors(
    scenario: str, ccnl_id: str, variant: str, evidence: Evidence
) -> tuple[str, ...]:
    """Return why a scenario a census row names verifies nothing.

    Returns:
        The errors of a reference case link or of a pytest node id that
        pytest does not collect; empty when the scenario holds.
    """
    if scenario.startswith(scenarios.REFERENCE_CASE):
        return scenarios.case_errors(scenario, ccnl_id, variant)
    return scenarios.node_errors(scenario, evidence.collected, ccnl_id)


def census_state(
    census: Census, evidence: Evidence
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Return the open rows of *census* and the objects it names that do not exist.

    Returns:
        The ids of the open rows, and one message per missing scenario,
        limitation or rule.
    """
    open_rows: list[str] = []
    errors: list[str] = []
    for row in census.requirements:
        links = row.links
        errors.extend(
            f"{row.id}: {error}"
            for s in row.scenarios
            for error in scenario_errors(s, census.ccnl_id, row.variant, evidence)
        )
        errors.extend(
            f"{row.id}: no limitation {i}"
            for i in links.limitations
            if i not in evidence.limitations
        )
        errors.extend(
            f"{row.id}: no rule {r}" for r in links.rules if r not in evidence.rules
        )
        if row_open(row, evidence):
            open_rows.append(row.id)
    return tuple(open_rows), tuple(errors)


def _sectors(ccnl: CCNL) -> frozenset[str]:
    meta = ccnl.meta
    return frozenset(meta.inps_sectors or {meta.tax_sector})


def assess(
    ccnl: CCNL,
    evidence: Evidence,
    engine: Iterable[ModelLimitation],
    years: tuple[int, ...],
    today: date | None = None,
) -> CcnlCompleteness:
    """Return how complete the model of *ccnl* is.

    Returns:
        Its census state, weak rules, limitations and capabilities.
    """
    meta = ccnl.meta
    census = load_census(meta.ccnl_id)
    open_rows, errors = ((), ()) if census is None else census_state(census, evidence)
    met, outside = ccnl_limitations(ccnl, engine, today)
    weak = evidence.weakness
    return CcnlCompleteness(
        ccnl_id=meta.ccnl_id,
        family=meta.family.id,
        readiness=str(ccnl.verification.readiness),
        census_rows=None if census is None else len(census.requirements),
        open_rows=open_rows,
        census_errors=errors,
        survey_errors=survey_gaps(load_survey(meta.ccnl_id), census),
        weak_rules=weak.by_ccnl.get(meta.ccnl_id, 0),
        shared_weak_rules=weak.common
        + sum(weak.by_sector.get(sector, 0) for sector in _sectors(ccnl))
        + weak.by_family.get(meta.territorial_family or "", 0),
        limitations=met,
        outside_input=outside,
        capabilities=non_native(ccnl, years, today),
        window_gaps=window_gaps(
            model_window(ccnl), Window.of(years, meta.in_force_from)
        ),
        renewal_due=renewal_due(ccnl, Window.of(years)),
        residuals=ccnl_residuals(ccnl, engine),
        awaiting=ccnl_awaiting(ccnl, engine, today),
    )


@dataclass(frozen=True)
class Report:
    """The completeness of every CCNL and the totals of the bundle.

    Attributes:
        rows: One per CCNL, most workers first.
        weak_rules: Weak payable rules of the bundle, those of the pending
            resources left out.
        open_limitations: Open limitations, each counted once.
        monetary_limitations: Those of them with a monetary impact.
        declared_residuals: Unsourced limitations, each counted once.
        window: The declared window.
        pending: Yearly resources whose sources are not published yet.
        awaiting: Limitations awaiting a publication not yet due.
    """

    rows: tuple[CcnlCompleteness, ...]
    weak_rules: int
    open_limitations: int
    monetary_limitations: int
    window: Window
    pending: tuple[str, ...] = ()
    declared_residuals: int = 0
    awaiting: tuple[ModelLimitation, ...] = ()

    @property
    def complete(self) -> tuple[CcnlCompleteness, ...]:
        """The complete CCNLs."""
        return tuple(row for row in self.rows if row.complete)

    @property
    def complete_except_residuals(self) -> tuple[CcnlCompleteness, ...]:
        """The CCNLs with only declared residuals left."""
        return tuple(row for row in self.rows if row.complete_except_residuals)

    @property
    def unready_verified(self) -> tuple[str, ...]:
        """The verified CCNLs with open work, each as an error message.

        A CCNL counts as verified only once nothing the model owes
        it is open: complete, or complete except declared residuals.
        """
        return tuple(
            f"{row.ccnl_id}: {row.readiness} while not complete ({row.status})"
            for row in self.rows
            if row.readiness in CLEARED
            and not (row.complete or row.complete_except_residuals)
        )

    @property
    def census_errors(self) -> tuple[str, ...]:
        """Every census error, prefixed by its CCNL."""
        return tuple(f"{r.ccnl_id}/{e}" for r in self.rows for e in r.census_errors)


def build_report(today: date | None = None) -> Report:
    """Assess every bundled CCNL.

    Args:
        today: The day the awaited publications are compared with; the
            current day by default.

    Returns:
        The report of the bundle.
    """
    day = today or _today()
    rules = inventory()
    pending = pending_data()
    ids = sorted((c.ccnl_id for c in list_contracts()), key=by_workers)
    ccnls = [load_ccnl(ccnl_id) for ccnl_id in ids]
    named = (
        s
        for ccnl in ccnls
        if (census := load_census(ccnl.meta.ccnl_id)) is not None
        for row in census.requirements
        for s in row.scenarios
    )
    engine = load_engine_limitations()
    every = (*engine, *(lim for ccnl in ccnls for lim in ccnl.limitations))
    opened = [lim for lim in every if still_open(lim, day)]
    covered = covered_rules(every)
    owed = [rule for rule in rules if rule_id(rule) not in covered]
    evidence = Evidence(
        weakness=weakness(owed, frozenset(pending)),
        rules=frozenset(map(rule_id, rules)),
        limitations=frozenset(lim.id for lim in every),
        open_limitations=frozenset(lim.id for lim in opened),
        collected=scenarios.collect(scenarios.scenario_files(named)),
    )
    years = supported_tax_years()
    return Report(
        rows=tuple(assess(ccnl, evidence, engine, years, day) for ccnl in ccnls),
        weak_rules=len(evidence.weakness.ids),
        open_limitations=len(evidence.open_limitations),
        monetary_limitations=sum(1 for lim in opened if lim.blocks),
        window=Window.of(years),
        pending=pending,
        declared_residuals=sum(
            1 for lim in every if lim.status is LimitationStatus.UNSOURCED
        ),
        awaiting=tuple(lim for lim in every if lim.awaited_on(day)),
    )


_HEADER = """\
# Completezza del modello { #model-completeness }

<!-- Generated by scripts/completeness/report.py; do not edit by hand. -->

Questa pagina indica se per ogni CCNL manca solo il confronto con buste paga
reali. Un CCNL è completo se il censimento elenca i requisiti e non resta
lavoro aperto: nessun requisito aperto, nessuna regola debole che incide sul
pagamento (`assumed` o `missing`), nessun limite aperto con effetto economico,
nessun limite senza un dato in input (`outside_input`) e nessuna funzione
lasciata a chi chiama, parziale o non calcolata.
Serve anche un esame del testo firmato. Ogni istituto e variante applicabile
deve avere una riga nel censimento con scenari. Le esclusioni richiedono
clausole e motivi. Il perimetro va verificato esplicitamente, anche se il
censimento è vuoto. Testi e clausole esaminati sono in
[surveys](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/README.md).
La lista iniziale dei controlli documentali mancanti ammette le mancanze già
note nei controlli automatici, ma non rende completi quei contratti. Può solo
ridursi.
Se restano solo residui dichiarati (`unsourced`: una ricerca documentata
nella legge, nelle prassi INPS e del Ministero e nel testo firmato non ha
trovato né una fonte né un valore di legge), il CCNL è *completo salvo residui
dichiarati*. Non resta lavoro aperto, ma i calcoli toccati non sono pagabili.
La completezza dice quanto contratto è presente nel modello. Lo
[stato della verifica](what-is-verified.md#completeness-and-readiness) dice
chi ha controllato i valori. La completezza è necessaria per la verifica:
un CCNL `ai_verified` o `human_verified` deve essere completo o completo
salvo residui dichiarati. Altrimenti `scripts/completeness/report.py --check`
fallisce. Un CCNL completo senza un nuovo controllo dei valori resta `draft`.
La [matrice di validazione](validation-matrix.md) mostra i confronti.
`scripts/completeness/report.py --strict` fallisce se un CCNL è incompleto.
"""


def render(report: Report) -> str:
    """Return the Markdown page of *report*.

    Returns:
        The page, ending with a newline.
    """
    lines = [
        _HEADER,
        (
            f"**Completi: {len(report.complete)}/{len(report.rows)} CCNL**; "
            f"completi salvo residui dichiarati: "
            f"{len(report.complete_except_residuals)}. "
            f"Dati inclusi: {report.weak_rules} regole deboli, "
            f"{report.open_limitations} limiti aperti "
            f"({report.monetary_limitations} con effetto economico), "
            f"{report.declared_residuals} residui dichiarati."
        ),
        "",
        (
            "Il censimento elenca i requisiti del contratto. Un contratto è "
            "completo se l'esame copre il testo firmato e ogni requisito è chiuso. "
            "Non devono esserci regole deboli che incidono sul pagamento, limiti "
            "economici aperti, dati mancanti o funzioni che il motore non calcola. "
            "Una ricerca documentata può lasciare residui dichiarati. I calcoli "
            "toccati restano non pagabili. Questa pagina controlla la completezza "
            "del modello, non la corrispondenza con una busta paga indipendente. "
            "Per i confronti vedi la [matrice di validazione](validation-matrix.md)."
        ),
        "",
        *_window_lines(report),
        "",
        (
            "| CCNL | Famiglia | Stato della verifica | Rinnovo previsto "
            "| Censimento | Mancanze |"
        ),
        "|---|---|---|---|---|---|",
    ]
    for row in report.rows:
        census = "mancante" if row.census_rows is None else f"{row.census_rows} righe"
        gaps = row.status
        renewal = row.renewal_due or "non indicato"
        lines.append(
            f"| [{row.ccnl_id}](../contracts/{row.ccnl_id}.md) | `{row.family}` "
            f"| {row.readiness} | {renewal} | {census} | {gaps} |"
        )
    return "\n".join(lines) + "\n"


def _window_lines(report: Report) -> list[str]:
    window = report.window
    pending = [f"- `{path}`" for path in report.pending] or ["- nessuno"]
    awaiting = [
        f"- `{lim.id}`: {lim.awaited.publication}, entro il {lim.awaited.expected_by}"
        for lim in sorted(report.awaiting, key=lambda lim: lim.id)
        if lim.awaited is not None
    ] or ["- nessuno"]
    return [
        "## Periodo dichiarato { #declared-window }",
        "",
        (
            f"Ogni CCNL è valutato dal {window.first_day} al {window.last_day}, "
            "negli anni fiscali supportati. Le tabelle retributive che iniziano "
            "dopo il primo giorno o finiscono prima dell'ultimo sono una mancanza. "
            "I dati storici precedenti al periodo, come la base INPS della malattia "
            "del mese prima e gli importi progressivi dell'anno, vengono dallo "
            "stato iniziale e dai dati dell'anno precedente nella richiesta, non "
            "dai dati inclusi."
        ),
        "",
        (
            "Dati futuri, elencati a parte dalle mancanze: un contratto che scade "
            "nel periodo conserva le ultime tabelle fino al rinnovo (colonna "
            "*Rinnovo previsto*). Queste risorse usano i valori dell'anno prima "
            "perché le fonti non sono ancora pubblicate. Le loro regole deboli "
            "non contano come mancanze:"
        ),
        "",
        *pending,
        "",
        (
            "Limiti in attesa di una pubblicazione con data nota "
            "(`awaiting_publication`): non contano come mancanze fino a quella "
            "data. Dopo tornano lavoro aperto. I calcoli toccati restano non pagabili:"
        ),
        "",
        *awaiting,
        "",
        (
            "Le funzioni sostituibili con un valore di chi chiama non sono "
            "mancanze se il motore le calcola con una regola del CCNL ("
            f"{', '.join(f'`{f}`' for f in sorted(RULE_BACKED))}), né se "
            "l'importo è noto solo al datore di lavoro:"
        ),
        "",
        *(f"- `{f}`: {reason}" for f, reason in sorted(BY_DESIGN.items())),
        "",
        "## Contratti { #contracts }",
    ]


def survey_regressions(
    report: Report, *, update: bool, baseline: Path | None = None
) -> set[str]:
    """Return the CCNLs missing a survey outside the baseline.

    With ``update`` the baseline (``SURVEY_BASELINE`` unless given) first
    shrinks to the CCNLs still missing one.

    Returns:
        The slugs of the regressions.
    """
    baseline = SURVEY_BASELINE if baseline is None else baseline
    missing = {
        row.ccnl_id for row in report.rows if "survey missing" in row.survey_errors
    }
    if update:
        previous = (
            set(json.loads(baseline.read_text("utf-8")))
            if baseline.exists()
            else missing
        )
        baseline.write_text(
            json.dumps(sorted(previous & missing), indent=2) + "\n", encoding="utf-8"
        )
    allowed = (
        set(json.loads(baseline.read_text("utf-8"))) if baseline.exists() else set()
    )
    return missing - allowed


def main(argv: list[str] | None = None) -> int:
    """Write the page, or check it with ``--check`` or ``--strict``.

    Returns:
        ``0`` on success; ``1`` on drift, on a census error, on a
        verified CCNL that is not complete, or with
        ``--strict`` while a CCNL has open work (declared residuals aside).
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on drift")
    parser.add_argument("--strict", action="store_true", help="fail if incomplete")
    parser.add_argument(
        "--update-survey-baseline",
        action="store_true",
        help="shrink the missing-survey baseline",
    )
    args = parser.parse_args(argv)
    report = build_report()
    regressions = survey_regressions(report, update=args.update_survey_baseline)
    for error in sorted(regressions):
        print(f"survey regression: {error} missing outside baseline")
    for error in report.census_errors:
        print(f"census error: {error}")
    for error in report.unready_verified:
        print(f"readiness error: {error}")
    text = render(report)
    failed = report.census_errors or report.unready_verified or regressions
    status = 1 if failed else 0
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_text("utf-8") != text:
            print(f"FAIL: {OUTPUT.relative_to(ROOT)} is out of date: run {__file__}")
            status = 1
    else:
        OUTPUT.write_text(text, encoding="utf-8")
    complete = len(report.complete)
    residual = len(report.complete_except_residuals)
    print(
        f"Complete: {complete}/{len(report.rows)} CCNLs; "
        f"complete except declared residuals: {residual}; "
        f"open: {len(report.rows) - complete - residual}."
    )
    if args.strict and complete + residual < len(report.rows):
        status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
