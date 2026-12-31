"""Regenerate the bundle counts quoted in ``docs/trust/``.

Every number the trust pages state about the bundle (ruleset readiness,
provenance statuses, reference cases, model limitations) sits between two markers and is
rendered from the data, never written by hand::

    <!-- trust:NAME -->...<!-- /trust:NAME -->

Run with::

    uv run python scripts/documentation/trust_count/generate.py

Check for drift without writing (for CI)::

    uv run python scripts/documentation/trust_count/generate.py --check

The check also fails on a marker with an unknown name and on a count that no
page quotes any more, so a deleted marker cannot hide a stale number.
"""

from __future__ import annotations

import re
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.parental.handlers import (
    PARENTAL_INCOME_LIMITATION,
)
from italian_payroll_engine.assurance.ruleset.services import (
    PROVISIONAL_INPS_RULESET,
    PROVISIONAL_RULESET,
)
from italian_payroll_engine.bundle.loaders import resources
from italian_payroll_engine.catalog import supported_tax_years
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.limitation.loaders import load_engine_limitations
from italian_payroll_engine.limitation.models import HOLDING
from italian_payroll_engine.limitation.scope.models import LimitationTrigger
from italian_payroll_engine.provenance.ruleset.models import RulesetReadiness
from italian_payroll_engine.sector.loaders import load_year_rules
from scripts.provenance import rules as payable_rules
from scripts.provenance.reference_case import check as reference_cases
from scripts.provenance.reference_case.generated import is_generated

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.limitation.models import ModelLimitation

ROOT = Path(__file__).resolve().parents[3]
TRUST_DIR = ROOT / "docs" / "trust"
MARKER_RE = re.compile(
    r"<!-- trust:(?P<name>[a-z0-9-]+) -->(?P<body>.*?)<!-- /trust:(?P=name) -->",
    re.DOTALL,
)


def _n(count: int) -> str:
    """Format *count* with a space as thousands separator, as the docs do.

    Returns:
        The formatted count, e.g. ``"5 705"``.
    """
    return f"{count:,}".replace(",", " ")


def _bundled_ccnls() -> list[CCNL]:
    return [load_ccnl(r.name.removesuffix(".json")) for r in resources("agreement")]


def _readiness_counts(ccnls: list[CCNL]) -> dict[str, str]:
    """Render the readiness distribution of the bundled CCNL rulesets.

    Returns:
        Snippets keyed by marker name.
    """
    counts = Counter(c.verification.readiness for c in ccnls)
    return {
        "ccnl-total": str(len(ccnls)),
        "readiness-draft": str(counts[RulesetReadiness.DRAFT]),
        "readiness-ai": str(counts[RulesetReadiness.AI_VERIFIED]),
        "readiness-human": str(counts[RulesetReadiness.HUMAN_VERIFIED]),
    }


def _provenance_counts(rules: tuple[payable_rules.PayableRule, ...]) -> dict[str, str]:
    """Render the provenance statuses of the payable rules.

    Returns:
        Snippets keyed by marker name.
    """
    ccnl = Counter(r.status for r in rules if r.file.startswith("agreement/"))
    fiscal = Counter(r.status for r in rules if not r.file.startswith("agreement/"))
    rows = [
        f"| `{s}` | {_n(ccnl[s])} | {_n(fiscal[s])} | {_n(ccnl[s] + fiscal[s])} |"
        for s in payable_rules.STATUSES
    ]
    header = [
        "| Stato | Regole dei CCNL | Blocchi fiscali | Totale |",
        "|---|---:|---:|---:|",
    ]
    accrual = Counter(r.status for r in rules if r.path == "accrual_rule")
    extra_months = {r.file for r in rules if r.path.startswith("additional_months")}
    extra_assumed = {
        r.file
        for r in rules
        if r.path.startswith("additional_months") and r.status == "assumed"
    }
    return {
        "provenance-table": "\n\n" + "\n".join([*header, *rows]) + "\n\n",
        "rules-verified": str(ccnl["verified"] + fiscal["verified"]),
        "rules-missing": str(ccnl["missing"] + fiscal["missing"]),
        "accrual-missing": str(accrual["missing"]),
        "accrual-assumed": str(accrual["assumed"]),
        "extra-months-assumed": f"{len(extra_assumed)} su {len(extra_months)}",
    }


def _reference_case_counts() -> dict[str, str]:
    """Count the reference cases by verification status.

    Returns:
        Snippets keyed by marker name.
    """
    paths = sorted(reference_cases.CASES_DIR.glob("*.json"))
    cases = [reference_cases.load_case(path) for path in paths]
    counts = reference_cases.count_by_status(cases)
    generated = sum(map(is_generated, cases))
    return {
        "reference-cases": str(sum(counts.values())),
        "reference-cases-source-linked": str(counts["source_linked"]),
        "reference-cases-verified": str(counts["verified"] - generated),
        "reference-cases-generated": str(generated),
    }


def _path_years(ccnls: list[CCNL], years: tuple[int, ...]) -> dict[str, set[int]]:
    """Find when the bundle's year-specific engine paths can be taken.

    Returns:
        The tax or competence years with provisional rules or a missing minimum.
    """
    sectors = {ccnl.meta.tax_sector for ccnl in ccnls}
    rules = [load_year_rules(year, sector, 1) for year in years for sector in sectors]
    minima = load_insured_absence_rates().parental.minimum_pension_yearly
    return {
        PROVISIONAL_RULESET: {
            r.year for r in rules if r.ruleset is not None and r.ruleset.provisional
        },
        PROVISIONAL_INPS_RULESET: {
            r.year
            for r in rules
            if r.inps_ruleset is not None and r.inps_ruleset.provisional
        },
        PARENTAL_INCOME_LIMITATION: set(years) - minima.keys(),
    }


def _limitation_effect(
    lim: ModelLimitation, year: int, first_year: int, path_years: set[int] | None
) -> str:
    """Classify a holding limit by when it can first block a payslip.

    Returns:
        The effect marker suffix.
    """
    scope = lim.applies_when
    start = max(scope.effective_from or date.min, date(first_year, 1, 1))
    end = scope.effective_until or date.max
    if (
        start >= end
        or not lim.blocks
        or scope.trigger is LimitationTrigger.OUTSIDE_INPUT
    ):
        return "none"
    if path_years is not None:
        eligible = {y for y in path_years if start.year <= y and date(y, 1, 1) < end}
        if year in eligible:
            return "current"
        if any(y > year for y in eligible):
            return "later"
        return "past" if eligible else "none"
    if start.year > year:
        return "later"
    return "past" if end <= date(year, 1, 1) else "current"


def _limitation_counts(ccnls: list[CCNL], year: int) -> dict[str, str]:
    """Render holding limits by effect on payslips and closed limits by basis.

    Returns:
        Snippets keyed by marker name.
    """
    years = supported_tax_years()
    paths = _path_years(ccnls, years)
    registry = [
        *load_engine_limitations(),
        *(lim for ccnl in ccnls for lim in ccnl.limitations),
    ]
    effects = Counter(
        _limitation_effect(lim, year, min(years), paths.get(lim.id))
        for lim in registry
        if lim.status in HOLDING
    )
    closures = Counter(lim.resolved_by for lim in registry)
    return {
        "limitations-closed": (
            f"Limiti chiusi con una fonte: {closures['source']}; "
            f"limiti chiusi con una nostra scelta: {closures['decision']}."
        ),
        "limitations-year": str(year),
        "limitations-holding": str(effects.total()),
        **{
            f"limitations-{key}": str(effects[key])
            for key in ("current", "later", "none")
        },
        "limitations-past": (
            f" Limiti che valgono solo per anni precedenti: {effects['past']}."
            if effects["past"]
            else ""
        ),
    }


def bundle_counts() -> dict[str, str]:
    """Render every count the trust pages may quote.

    Returns:
        Snippets keyed by marker name.
    """
    ccnls = _bundled_ccnls()
    return {
        **_readiness_counts(ccnls),
        **_provenance_counts(payable_rules.inventory()),
        **_reference_case_counts(),
        **_limitation_counts(ccnls, datetime.now(ZoneInfo("Europe/Rome")).year),
    }


def render(text: str, counts: Mapping[str, str]) -> tuple[str, set[str]]:
    """Fill every marker of *text* whose name is a known count.

    A marker with an unknown name is left as it is.

    Returns:
        The filled text and the names of all its markers, known or not.
    """
    names: set[str] = set()

    def _fill(match: re.Match[str]) -> str:
        name = match["name"]
        names.add(name)
        if name not in counts:
            return match[0]
        return f"<!-- trust:{name} -->{counts[name]}<!-- /trust:{name} -->"

    return MARKER_RE.sub(_fill, text), names


@dataclass(frozen=True)
class TrustPages:
    """Outcome of rendering the trust pages against the bundle counts.

    Attributes:
        changed: Pages whose content changes, with their new content.
        unknown: Marker names that match no count.
        unused: Count names that no page quotes.
    """

    changed: dict[Path, str]
    unknown: list[str]
    unused: list[str]


def render_pages(trust_dir: Path, counts: Mapping[str, str]) -> TrustPages:
    """Render the trust pages of *trust_dir* without writing them.

    Returns:
        The changed pages and the marker problems found.
    """
    changed: dict[Path, str] = {}
    names: set[str] = set()
    for page in sorted(trust_dir.glob("*.md")):
        text = page.read_text(encoding="utf-8")
        filled, page_names = render(text, counts)
        names |= page_names
        if filled != text:
            changed[page] = filled
    return TrustPages(
        changed=changed,
        unknown=sorted(names - set(counts)),
        unused=sorted(set(counts) - names),
    )


def _marker_errors(pages: TrustPages) -> list[str]:
    errors = [f"unknown trust count marker: {name}" for name in pages.unknown]
    errors += [f"count quoted by no trust page: {name}" for name in pages.unused]
    return errors


def main(argv: list[str] | None = None, *, trust_dir: Path = TRUST_DIR) -> int:
    """Write the counts into the trust pages, or check them with ``--check``.

    Returns:
        Process exit code: 1 on drift or on a marker problem.
    """
    args = sys.argv[1:] if argv is None else argv
    pages = render_pages(trust_dir, bundle_counts())
    errors = _marker_errors(pages)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    if "--check" not in args:
        for page, content in pages.changed.items():
            page.write_text(content, encoding="utf-8")
        print(f"Updated {len(pages.changed)} trust page(s).")
        return 0
    if pages.changed:
        names = ", ".join(page.name for page in pages.changed)
        print(f"Trust counts out of date in: {names}", file=sys.stderr)
        print(
            "Run: uv run python scripts/documentation/trust_count/generate.py",
            file=sys.stderr,
        )
        return 1
    print("OK: docs/trust/ counts match the bundle.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
