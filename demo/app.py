# ruff: file-ignore[implicit-namespace-package]
"""ccnl-engine Pyodide glue: runs in the browser via Pyodide.

Every public function returns a JSON string, so that values cross the
Python/JS boundary without type ambiguity (Decimal, date, ...).  The demo
computes a whole competence year: the annual figures are the sum of its runs,
never a month multiplied by the number of monthly payments.
"""

from __future__ import annotations

import json
import operator
from collections import defaultdict
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING, Any
from urllib.parse import unquote, urlsplit

from ccnl_engine import (
    CompetenceYearPlan,
    CompetenceYearResult,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodFacts,
    engine_version,
)
from ccnl_engine.catalog import (
    RulesetKind,
    get_ccnl,
    municipalities,
    regions,
    supported_tax_years,
)
from ccnl_engine.inputs import (
    Apprentice,
    ContributableHours,
    ContributionHistory,
    FixedTerm,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.surtax.jurisdiction.provinces import PROVINCE_REGIONS
from ccnl_engine.surtax.loaders import load_surtax_rules
from ccnl_engine.territorial.loaders import load_territorial_tables
from ccnl_engine.run.types import PeriodId

if TYPE_CHECKING:
    from ccnl_engine.surtax.table.models import ComunaleEntry
    from ccnl_engine import PeriodResult

#: First day of the cohort the IVS massimale applies to (L. 335/1995 art. 2 c. 18).
_IVS_COHORT_START = date(1996, 1, 1)
#: Weeks in a month, for the contributable hours of a domestic worker.
_WEEKS_PER_MONTH = Decimal(52) / Decimal(12)
_CENT = Decimal("0.01")
#: Full-time week the form proposes.
_FULL_TIME_HOURS = 40
#: Ledger accounts the breakdown sums over the year.
_ACCOUNTS = (
    "employee_contributions",
    "ordinary_tax",
    "surtax",
    "credits",
    "bilateral_fund_employee",
    "pension_fund_employee",
    "employer_contributions",
    "bilateral_fund_employer",
    "pension_fund_employer",
    "non_cash_benefits",
    "tfr_accrual",
)
_HTTP = ("http://", "https://")
_EARNINGS = {
    "base_salary_earning": "base_salary",
    "seniority_earning": "seniority",
    "fixed_allowance_earning": "allowance",
    "conditional_allowance_earning": "allowance",
}


def _latest_bundled_year() -> int:
    """Return the most recent bundled tax year up to the current one.

    The catalogue lists the tax years the bundle holds; a year after the
    current one is not offered, so the demo never computes on data of a
    year still to come.

    Returns:
        The latest bundled tax year that is not in the future.

    Raises:
        RuntimeError: If no bundled tax year is up to the current one.
    """
    years = [y for y in supported_tax_years() if y <= datetime.now(UTC).year]
    if not years:
        msg = "No bundled tax year up to the current one"
        raise RuntimeError(msg)
    return max(years)


_DEFAULT_YEAR = _latest_bundled_year()
_ENGINE = PayrollEngine.bundled()


def list_regioni() -> str:
    """Return JSON list of regions with addizionale regionale data.

    Returns:
        JSON-encoded list of ``{code, name}`` dicts ordered by name, where
        ``code`` is the region code the engine expects.
    """
    return json.dumps([
        {"code": r.code, "name": r.name} for r in regions(_DEFAULT_YEAR)
    ])


def list_comuni() -> str:
    """Return JSON list of comuni with addizionale comunale data.

    Returns:
        JSON-encoded sorted list of ``{code, name, region}`` dicts, one per
        comune that has a rate in the current year's data, ordered by name;
        ``region`` is the region of its province in that year's MEF list
        (the domicilio fiscale is one place), ``null`` when not stated.
    """
    table = load_surtax_rules(_DEFAULT_YEAR).comunale
    return json.dumps([
        {"code": c.code, "name": c.name, "region": _region_of(table.get(c.code))}
        for c in municipalities(_DEFAULT_YEAR)
    ])


def _region_of(entry: ComunaleEntry | None) -> str | None:
    if entry is None or entry.provincia is None:
        return None
    return PROVINCE_REGIONS.get(entry.provincia)


def list_provinces() -> str:
    """Return JSON list of the province codes a place of work can take.

    Returns:
        JSON-encoded list of ``{code, name}``: ``IT-`` and the sigla.
    """
    return json.dumps([
        {"code": f"IT-{sigla}", "name": sigla} for sigla in sorted(PROVINCE_REGIONS)
    ])


def load_ccnl_territory(ccnl_id: str) -> str:
    """Return the provinces whose tables a CCNL pays, for the work province.

    Returns:
        JSON ``{family, every_province, provinces}``: ``family`` ``null``
        for a CCNL without provincial tables; ``provinces`` those the
        bundled tables cover.
    """
    meta = load_ccnl(ccnl_id).meta
    family = meta.territorial_family
    tables = () if family is None else load_territorial_tables(family)
    return json.dumps({
        "family": family,
        "every_province": meta.territorial_coverage == "every_province",
        "provinces": sorted({p for t in tables for p in t.provinces}),
    })


def load_ccnl_form(ccnl_id: str) -> str:
    """Return what the form of a CCNL asks and proposes.

    Returns:
        JSON ``{household, full_time_hours}``: ``household`` true when the
        employer is a family, which has no size and withholds no tax;
        ``full_time_hours`` the week to propose, 40 or the hours up to which
        the CCNL pays its minimum when fewer.
    """
    ceiling = load_ccnl(ccnl_id).parameters.flat_pay_max_weekly_hours
    return json.dumps({
        "household": not get_ccnl(ccnl_id).withholding_agent,
        "full_time_hours": min(ceiling or _FULL_TIME_HOURS, _FULL_TIME_HOURS),
    })


def list_ccnls() -> str:
    """Return JSON list of all available CCNLs, sorted by name.

    Returns:
        JSON-encoded list of ``{id, name, readiness}`` dicts, one per
        bundled CCNL, from :meth:`PayrollEngine.list_contracts`.
    """
    result = [
        {"id": c.ccnl_id, "name": c.name, "readiness": str(c.readiness)}
        for c in _ENGINE.list_contracts()
    ]
    result.sort(key=operator.itemgetter("name"))
    return json.dumps(result)


def default_year() -> str:
    """Return the JSON number of the year the demo computes.

    Returns:
        The latest bundled tax year that is not in the future.
    """
    return json.dumps(_DEFAULT_YEAR)


def lists() -> str:
    """Return every list the forms offer before a CCNL is chosen.

    Listing the CCNLs reads and verifies the whole bundle, seconds in a
    browser: the site build writes this as ``lists.json``, and a page calls
    it only when that file is missing or made for another year.

    Returns:
        JSON ``{year, ccnls, regioni, comuni, provinces}``.
    """
    return json.dumps({
        "year": _DEFAULT_YEAR,
        "ccnls": json.loads(list_ccnls()),
        "regioni": json.loads(list_regioni()),
        "comuni": json.loads(list_comuni()),
        "provinces": json.loads(list_provinces()),
    })


def _months_in_force(ccnl_id: str, year: int) -> dict[str, list[int]]:
    """Return the months of ``year`` each level of the CCNL can be paid in.

    Returns:
        The months 1-12 a run of each level accepts, by level code; a level
        in force in no month of the year is absent.
    """
    months: dict[str, set[int]] = {}
    for subsector in (None, *_subsectors(ccnl_id)):
        for month in range(1, 13):
            period = PeriodId(year, month)
            for level in _ENGINE.list_levels(
                ccnl_id, period=period, subsector=subsector
            ):
                months.setdefault(level.code, set()).add(month)
    return {code: sorted(found) for code, found in months.items()}


def _subsectors(ccnl_id: str) -> tuple[str, ...]:
    """Return the employer sub-sectors some level of the CCNL is reserved to.

    Returns:
        The sub-sectors in the order the levels first name them.
    """
    found = dict.fromkeys(s for lv in load_ccnl(ccnl_id).levels for s in lv.subsectors)
    return tuple(found)


def _level_out_of_force(level: str, months: list[int]) -> dict[str, Any]:
    """Return the error of a year the level does not cover in full.

    Returns:
        The error payload, naming the months the level is not in force.
    """
    missing = [m for m in range(1, 13) if m not in months]
    msg = (
        f"level {level} is not in force in months {missing} of {_DEFAULT_YEAR}: "
        "the demo simulates the whole year, so choose a level in force in every "
        "month"
    )
    return {"error": msg, "level_months_out_of_force": missing}


def load_ccnl_levels(ccnl_id: str) -> str:
    """Return JSON list of the levels of a CCNL in force in the demo year.

    A level that ceased before the year (or starts after it) is left out; a
    level in force in part of the year lists the months it covers, so the
    form can mark it and the result can name the months it cannot price.

    Args:
        ccnl_id: Slug of the CCNL (e.g. ``metalmeccanico-federmeccanica``).

    Returns:
        JSON-encoded list of ``{code, description, months, subsectors,
        category}`` dicts in the order of the CCNL; ``months`` is ``null`` for
        a level in force in every month of the year; ``subsectors`` lists the
        employer sub-sectors the level is reserved to, empty when any employer
        has it; ``category`` is the one the level fixes, ``null`` when open.
    """
    in_force = _months_in_force(ccnl_id, _DEFAULT_YEAR)
    ccnl = load_ccnl(ccnl_id)
    levels = {
        level.code: level
        for subsector in (None, *_subsectors(ccnl_id))
        for level in _ENGINE.list_levels(ccnl_id, subsector=subsector)
    }
    return json.dumps([
        {
            "code": level.code,
            "description": level.description,
            "months": None if len(in_force[level.code]) == 12 else in_force[level.code],
            "subsectors": list(ccnl.level_by_code(level.code).subsectors),
            "category": None if level.category is None else str(level.category),
        }
        for level in levels.values()
        if level.code in in_force
    ])


def load_level_tracks(ccnl_id: str, level_code: str, subsector: str = "") -> str:
    """Return JSON list of apprenticeship tracks for a given level.

    The level is read in the classification of ``subsector``, as the form
    lists it: a level reserved to a sub-sector is not in the ordinary one.

    Args:
        ccnl_id: Slug of the CCNL.
        level_code: Level code within the CCNL.
        subsector: The employer sub-sector chosen, ``""`` for the ordinary.

    Returns:
        JSON list of ``{name, named}``, ``named`` true for a track the
        engine follows only when the visitor chooses it; ``[]`` when none.
    """
    levels = _ENGINE.list_levels(ccnl_id, subsector=subsector or None)
    level = next((lv for lv in levels if lv.code == level_code), None)
    if level is None:
        return json.dumps([])
    return json.dumps([
        {"name": name, "named": name in level.named_tracks}
        for name in level.apprenticeship_tracks
    ])


def _contract(params: dict[str, Any]) -> Permanent | FixedTerm | Apprentice:
    """Return the contract type the parameters name.

    Returns:
        The contract instance of ``params["contract"]``.

    Raises:
        ValueError: When the contract type is not one the demo offers.
    """
    kind = params.get("contract", "permanent")
    if kind == "permanent":
        return Permanent()
    if kind == "fixed_term":
        return FixedTerm()
    if kind == "apprentice":
        return Apprentice(
            months_elapsed=int(params.get("apprentice_months") or 0),
            track=str(params.get("track") or "") or None,
        )
    code = "unsupported_contract"
    raise ValueError(code)


def _hours(params: dict[str, Any]) -> tuple[WeeklyHours | None, WeeklyHours | None]:
    """Return the weekly and full-time weekly hours of the employment.

    Full time with no stated hours is the full time of the CCNL: no hours are
    passed, except for a domestic CCNL, which always needs them.

    Returns:
        ``(weekly_hours, full_time_weekly_hours)``, both ``None`` for a
        full-time employment of a non-domestic CCNL.
    """
    full_time = int(params.get("full_time_hours") or _FULL_TIME_HOURS)
    pct = Decimal(str(params.get("part_time_pct") or 100))
    if pct >= 100 and not params.get("domestic"):
        return None, None
    weekly = Decimal(full_time) * pct / 100
    if weekly != weekly.quantize(_CENT):
        weekly = weekly.quantize(_CENT)
    return WeeklyHours(weekly), WeeklyHours(Decimal(full_time))


def _employment(params: dict[str, Any], ccnl_id: str) -> Employment:
    """Build the employment from the parameters of the form.

    Returns:
        The :class:`Employment` of the scenario.
    """
    months = params.get("seniority_months")
    seniority = (
        SeniorityFact(
            int(months), date(_DEFAULT_YEAR, 1, 1), SenioritySource.EMPLOYER_RECORDS
        )
        if months not in {None, ""}
        else None
    )
    history = (
        ContributionHistory(first_enrolled_on=_IVS_COHORT_START)
        if params.get("first_enrolled_after_1995")
        else None
    )
    weekly, full_time = _hours(params)
    return Employment(
        ccnl_id=ccnl_id,
        level_code=str(params["level"]),
        contract_type=_contract(params),
        category=WorkerCategory(params["category"]) if params.get("category") else None,
        seniority=seniority,
        contribution_history=history,
        weekly_hours=weekly,
        full_time_weekly_hours=full_time,
    )


def _accounts(year: CompetenceYearResult) -> dict[str, float]:
    """Sum the ledger entries of the year per account.

    Returns:
        The annual amount of each account of :data:`_ACCOUNTS`.
    """
    totals: dict[str, Decimal] = defaultdict(Decimal)
    for result in year.period_results:
        for entry in result.ledger_entries:
            totals[entry.account.value] += entry.amount
    return {account: float(totals[account]) for account in _ACCOUNTS}


def _irpef(year: CompetenceYearResult) -> dict[str, float]:
    """Return the annual IRPEF figures the last run of the year settles on.

    Returns:
        ``taxable_income``, ``irpef_gross``, ``work_deduction`` and
        ``ulteriore_detrazione``; empty when no run withholds IRPEF (a
        household employer is not a withholding agent).
    """
    keys = {
        "projected_taxable": "taxable_income",
        "irpef_gross": "irpef_gross",
        "work_deduction": "work_deduction",
        "ulteriore_detrazione": "ulteriore_detrazione",
    }
    for result in reversed(year.period_results):
        for decision in result.decisions:
            if decision.capability == "irpef" and "irpef_gross" in decision.inputs:
                return {
                    name: float(Decimal(str(decision.inputs.get(key, 0))))
                    for key, name in keys.items()
                }
    return {}


def _months_not_computed(year: CompetenceYearResult) -> list[int]:
    """Return the months of the year with no ordinary run.

    A CCNL whose pay tables start during the year leaves the months before
    out: the totals are then those of part of the year.

    Returns:
        The months 1-12 without a regular run, in order.
    """
    paid = {
        r.run.month
        for r in year.period_results
        if r.run is not None and r.run.run_kind == "regular"
    }
    return [month for month in range(1, 13) if month not in paid]


def _surtax_due(year: CompetenceYearResult) -> dict[str, float | None]:
    """Return the surtaxes on the income of the year, withheld in the next one.

    The acconto of the next year is not counted: it is a payment towards the
    surtax of that year.

    Returns:
        ``{regional, municipal}``: zero when the worker is exempt, ``None``
        when the residence is not stated or no tax is withheld.
    """
    final = year.period_results[-1]
    decided = {d.capability for d in final.decisions if d.inputs.get("table")}
    due: dict[str, Decimal] = defaultdict(Decimal)
    for obligation in final.closing_state.cash.obligations.surtax:
        due[obligation.component.value] += obligation.plan.original_amount
    return {
        name: float(due[component]) if capability in decided else None
        for name, component, capability in (
            ("regional", "regional_balance", "addizionale_regionale"),
            ("municipal", "municipal_balance", "addizionale_comunale"),
        )
    }


def _reference_month(year: CompetenceYearResult) -> PeriodResult:
    """Return the last regular run of the year: the monthly pay shown.

    Returns:
        The result of the last regular run, or the last run of the year.
    """
    regular = [
        r
        for r in year.period_results
        if r.run is not None and r.run.run_kind == "regular"
    ]
    return (regular or list(year.period_results))[-1]


def _trace(month: PeriodResult) -> list[dict[str, Any]]:
    """Return the earnings of the reference month, in pay item order.

    Returns:
        One ``{category, code, amount}`` per earning, one ``other`` for what
        the month settles beside them (unused leave, for example), then the
        gross: the steps always add up to it.
    """
    steps: list[dict[str, Any]] = [
        {
            "category": _EARNINGS[item.kind],
            "code": getattr(item, "allowance_code", "") or "",
            "amount": float(item.amount),
        }
        for item in month.pay_items
        if item.kind in _EARNINGS and item.amount
    ]
    other = month.period_gross - sum(
        (item.amount for item in month.pay_items if item.kind in _EARNINGS), Decimal(0)
    )
    if other:
        steps.append({"category": "other", "code": "", "amount": float(other)})
    steps.append({"category": "gross", "code": "", "amount": float(month.period_gross)})
    return steps


def _ruleset(year: CompetenceYearResult) -> dict[str, Any]:
    """Return readiness and confidence of the CCNL ruleset the year read.

    Returns:
        ``{readiness, confidence, production}``; ``readiness`` is ``None``
        when the CCNL has no ruleset identity.
    """
    for ruleset in year.rulesets:
        if ruleset.kind is RulesetKind.CCNL:
            return {
                "readiness": str(ruleset.readiness) if ruleset.readiness else None,
                "confidence": str(ruleset.confidence),
                "production": ruleset.is_production,
            }
    return {"readiness": None, "confidence": None, "production": False}


def _sources(ccnl_id: str) -> list[dict[str, Any]]:
    """Return the documents the CCNL file cites, each address once.

    Of two entries with the same address the one with a title of its own is
    kept; an entry titled by its address is named by file and site.

    Returns:
        One ``{title, url, kind, date}`` per source; ``url`` is ``None``
        unless it is a public HTTP address.
    """
    found: dict[str, dict[str, Any]] = {}
    for source in get_ccnl(ccnl_id).sources:
        named = not source.title.startswith(_HTTP)
        key = source.url or source.title
        if key in found and not named:
            continue
        found[key] = {
            "title": source.title if named else _file_name(source.title),
            "url": source.url if source.url.startswith(_HTTP) else None,
            "kind": str(source.kind),
            "date": source.published_on.isoformat() if source.published_on else None,
        }
    return list(found.values())


def _file_name(url: str) -> str:
    """Return the file a URL ends with and its site, or the site alone.

    Returns:
        ``file (site)``, readable where the address is not.
    """
    parts = urlsplit(url)
    site = parts.netloc.removeprefix("www.")
    name = unquote(parts.path.rstrip("/").rpartition("/")[2])
    return f"{name} ({site})" if name else site


def _facts(params: dict[str, Any], employment: Employment) -> PeriodFacts:
    """Return the facts every run of the year shares.

    A domestic worker is assumed to work and be paid the contractual weekly
    hours in every month.

    Returns:
        The default :class:`PeriodFacts` of the plan.
    """
    hours = (
        ContributableHours(
            (Decimal(employment.weekly_hours.value) * _WEEKS_PER_MONTH).quantize(_CENT)
        )
        if params.get("domestic") and employment.weekly_hours is not None
        else None
    )
    return PeriodFacts(
        regione=str(params.get("regione") or "") or None,
        comune_belfiore=str(params.get("comune") or "") or None,
        work_province=str(params.get("work_province") or "") or None,
        contributable_hours=hours,
    )


def _scenario_plan(params: dict[str, Any]) -> CompetenceYearPlan:
    """Build the exact engine inputs shared by calculation and snippet.

    Returns:
        The competence-year plan for the form parameters.
    """
    ccnl_id = str(params["ccnl"])
    params["domestic"] = not get_ccnl(ccnl_id).withholding_agent
    employment = _employment(params, ccnl_id)
    return CompetenceYearPlan(
        year=_DEFAULT_YEAR,
        employment=employment,
        employer=EmployerProfile(
            headcount=Headcount(int(params.get("headcount") or 1)),
            subsector=str(params.get("subsector") or "") or None,
        ),
        default_facts=_facts(params, employment),
    )


def compute_salary(params_json: str) -> str:
    """Compute the competence year of a scenario.

    Args:
        params_json: JSON object with ``ccnl`` (slug), ``level``,
            ``contract`` (``permanent``, ``fixed_term`` or ``apprentice``),
            ``headcount``, and optionally ``part_time_pct``,
            ``full_time_hours``, ``seniority_months`` (months of service on
            1 January; ``null`` when not stated), ``apprentice_months``,
            ``track``, ``regione``, ``comune`` and
            ``first_enrolled_after_1995``.

    Returns:
        JSON-encoded result dict or ``{"error": "..."}`` on failure.
    """
    try:
        params: dict[str, Any] = json.loads(params_json)
        ccnl_id = str(params["ccnl"])
        months = _months_in_force(ccnl_id, _DEFAULT_YEAR).get(str(params["level"]), [])
        if len(months) < 12:
            return json.dumps(_level_out_of_force(str(params["level"]), months))
        year = _ENGINE.calculate_competence_year(_scenario_plan(params))
    except ValueError as exc:
        if str(exc) == "unsupported_contract":
            return json.dumps({"error_code": "unsupported_contract"})
        return json.dumps({"error": str(exc)})
    except Exception as exc:  # noqa: BLE001
        return json.dumps({"error": str(exc)})
    return json.dumps(_payload(params, ccnl_id, get_ccnl(ccnl_id).name, year))


def _payload(
    params: dict[str, Any],
    ccnl_id: str,
    ccnl_name: str,
    year: CompetenceYearResult,
) -> dict[str, Any]:
    """Return the figures the demo shows for a computed year.

    Returns:
        The JSON-ready result of :func:`compute_salary`.
    """
    month = _reference_month(year)
    weekly, _ = _hours(params)
    runs = len(year.period_results)
    annual_net = float(year.annual_net)
    return {
        "ccnl_id": ccnl_id,
        "ccnl_name": ccnl_name,
        "level_code": params["level"],
        "contract": params.get("contract", "permanent"),
        "part_time_pct": float(params.get("part_time_pct") or 100),
        "weekly_hours": None if weekly is None else str(weekly.value),
        "year": _DEFAULT_YEAR,
        "engine_version": engine_version,
        "bundle_version": year.bundle_version or "",
        "runs": runs,
        "months_not_computed": _months_not_computed(year),
        "monthly_gross": float(month.period_gross),
        "months": [
            {
                "month": result.run.month if result.run is not None else 0,
                "kind": str(result.run.run_kind)
                if result.run is not None
                else "regular",
                "gross": float(result.period_gross),
                "net": float(result.period_net),
                "employer_cost": float(result.period_employer_cost),
            }
            for result in year.period_results
        ],
        "trace": _trace(month),
        "annual_gross": float(year.annual_gross),
        "annual_net": annual_net,
        "net_average": annual_net / runs if runs else 0.0,
        "annual_employer_cost": float(year.annual_employer_cost),
        "accounts": _accounts(year),
        "irpef": _irpef(year),
        "surtax_due": _surtax_due(year),
        "withholding_agent": not params["domestic"],
        "ruleset": _ruleset(year),
        "rulesets": [
            {
                "id": r.identity.id,
                "version": r.identity.version,
                "readiness": str(r.readiness) if r.readiness else None,
                "confidence": str(r.confidence),
            }
            for r in year.rulesets
        ],
        "sources": _sources(ccnl_id),
        "payability": str(year.assurance.payability),
        "net_payable": year.assurance.is_net_pay_payable,
        "blockers": [
            {"code": str(b.code), "feature": b.feature, "detail": b.detail}
            for b in year.blockers
        ],
        "issues": [{"code": i.code, "message": i.message} for i in year.issues],
        "territorial_notice": next(
            (i.message for i in year.issues if i.code == "work_province_unknown"),
            None,
        ),
        "decisions": sorted({(d.capability, str(d.status)) for d in year.decisions}),
    }


def scenario_snippet(params_json: str) -> str:
    """Return the Python code that computes the scenario with the public API.

    Args:
        params_json: The parameters of :func:`compute_salary`.

    Returns:
        JSON-encoded ``{"code": "..."}``: a script that prints the annual
        gross, net and employer cost :func:`compute_salary` shows.
    """
    params: dict[str, Any] = json.loads(params_json)
    plan = _scenario_plan(params)
    employment = plan.employment
    facts = plan.default_facts
    inputs = {"Permanent", "FixedTerm", "Apprentice"} & {
        type(employment.contract_type).__name__
    }
    fields = [
        f"ccnl_id={json.dumps(employment.ccnl_id)}",
        f"level_code={json.dumps(employment.level_code)}",
        f"contract_type={_contract_code(employment)}",
    ]
    if employment.category is not None:
        inputs.add("WorkerCategory")
        fields.append(f"category=WorkerCategory.{employment.category.name}")
    if employment.seniority is not None:
        inputs |= {"SeniorityFact", "SenioritySource"}
        fields.append(
            f"seniority=SeniorityFact({employment.seniority.months}, "
            f"date.fromisoformat({json.dumps(employment.seniority.as_of.isoformat())}), "
            f"SenioritySource.{employment.seniority.source.name})"
        )
    if employment.contribution_history is not None:
        inputs.add("ContributionHistory")
        fields.append(
            "contribution_history=ContributionHistory(first_enrolled_on="
            f"date.fromisoformat({json.dumps(employment.contribution_history.first_enrolled_on.isoformat())}))"
        )
    if employment.weekly_hours is not None and employment.full_time_weekly_hours:
        inputs.add("WeeklyHours")
        weekly = employment.weekly_hours.value
        full_time = employment.full_time_weekly_hours.value
        fields.extend((
            f'weekly_hours=WeeklyHours(Decimal("{weekly}"))',
            f'full_time_weekly_hours=WeeklyHours(Decimal("{full_time}"))',
        ))
    fact_fields = []
    if facts.regione:
        fact_fields.append(f"regione={json.dumps(facts.regione)}")
    if facts.comune_belfiore:
        fact_fields.append(f"comune_belfiore={json.dumps(facts.comune_belfiore)}")
    if facts.work_province:
        fact_fields.append(f"work_province={json.dumps(facts.work_province)}")
    if facts.contributable_hours is not None:
        inputs.add("ContributableHours")
        fact_fields.append(
            "contributable_hours=ContributableHours("
            f"Decimal({json.dumps(str(facts.contributable_hours.value))}))"
        )
    lines = [
        *(["from datetime import date"] if "date." in "".join(fields) else []),
        *(
            ["from decimal import Decimal"]
            if "Decimal(" in "".join(fields + fact_fields)
            else []
        ),
        "",
        "from ccnl_engine import (",
        "    CompetenceYearPlan,",
        "    EmployerProfile,",
        "    Employment,",
        "    Headcount,",
        "    PayrollEngine,",
        "    PeriodFacts,",
        ")",
        f"from ccnl_engine.inputs import {', '.join(sorted(inputs))}",
        "",
        "engine = PayrollEngine.bundled()  # simulation: readiness reported, not enforced",
        "year = engine.calculate_competence_year(",
        "    CompetenceYearPlan(",
        f"        year={plan.year},",
        "        employment=Employment(",
        *(f"            {field}," for field in fields),
        "        ),",
        (
            "        employer=EmployerProfile("
            f"headcount=Headcount({plan.employer.headcount.value})"
            + (
                f", subsector={json.dumps(plan.employer.subsector)}"
                if plan.employer.subsector
                else ""
            )
            + "),"
        ),
        f"        default_facts=PeriodFacts({', '.join(fact_fields)}),",
        "    )",
        ")",
        'print("Gross:", year.annual_gross)',
        'print("Net:", year.annual_net)',
        'print("Employer cost:", year.annual_employer_cost)',
        'print("Payable:", year.is_payable)',
    ]
    return json.dumps({"code": "\n".join(lines).lstrip("\n") + "\n"})


def _contract_code(employment: Employment) -> str:
    """Return the constructor call of the contract type of ``employment``.

    Returns:
        ``Permanent()``, ``FixedTerm()`` or ``Apprentice(...)``.
    """
    contract = employment.contract_type
    if isinstance(contract, Apprentice):
        track = f", track={json.dumps(contract.track)}" if contract.track else ""
        return f"Apprentice(months_elapsed={contract.months_elapsed}{track})"
    return f"{type(contract).__name__}()"
