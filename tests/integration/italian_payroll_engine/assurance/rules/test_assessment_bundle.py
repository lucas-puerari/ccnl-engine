"""Assurance of the bundled CCNLs: the first level of each, June 2026.

Every CCNL of the bundle is run once, for its first level, on a regular run
of June 2026 with no event, for a worker resident in Milan with no
dependant, no role, not enrolled in a pension fund, hired on 1 January 2026
with no month lost of the period an una tantum covers, and who waived the
renewal regime of L. 199/2025 art. 1 c. 7 in writing
(:mod:`tests.integration.italian_payroll_engine.irpef.declaration.builders`).  A run the
engine rejects before
producing a result is left out: it exposes no amount to pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollEngineError,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FamilyComposition,
    NoPensionFund,
    Permanent,
)
from italian_payroll_engine.period.repositories import (
    BundledKnowledgeRepository,
)
from italian_payroll_engine.results import BlockerCode
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_WEAK = frozenset({"assumed", "missing"})
_MINIMUM_UNDETERMINED = "inps_minimum_base_undetermined"
_INPS = frozenset({"inps_employee", "inps_employer"})
#: Blockers that state why a capability is open.
_CAUSES = frozenset({
    BlockerCode.MISSING_FACT,
    BlockerCode.REQUIREMENT_UNRESOLVED,
    BlockerCode.CALCULATION_ISSUE,
    BlockerCode.CAPABILITY_NOT_COMPUTED,
})
#: A full month of ordinary hours, which a CCNL paying by the hour reads.
_FACTS = PeriodFacts(
    regione="IT-25",
    comune_belfiore="F205",
    family_composition=FamilyComposition(),
    ordinary_hours_worked=ContributableHours(Decimal(173)),
)


def _june(engine: PayrollEngine, slug: str, level: str) -> PeriodResult | None:
    try:
        return engine.calculate_period(
            PeriodInput(
                run=PayrollRun.regular(2026, 6),
                payment_date=date(2026, 6, 27),
                employment=Employment(
                    ccnl_id=slug,
                    level_code=level,
                    seniority=new_hire(),
                    roles=frozenset(),
                    pension_fund=NoPensionFund(),
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(date(2026, 1, 1)),
                    una_tantum_reduced_months=Decimal(0),
                ),
                employer=EmployerProfile(
                    headcount=Headcount(50), contractual_funds=frozenset()
                ),
                facts=_FACTS,
                prior_year=RENEWAL_WAIVED,
            )
        )
    except (PayrollEngineError, ValueError):
        return None


@pytest.fixture(scope="module")
def results() -> dict[str, PeriodResult]:
    """Return the June 2026 result of each CCNL that produces one.

    Returns:
        Results by CCNL id.
    """
    engine, repo = PayrollEngine.bundled(), BundledKnowledgeRepository()
    computed: dict[str, PeriodResult] = {}
    for info in PayrollEngine.bundled().list_contracts():
        slug = info.ccnl_id
        result = _june(engine, slug, repo.load_ccnl(slug).levels[0].code)
        if result is not None:
            computed[info.ccnl_id] = result
    return computed


def test_most_contracts_produce_a_result(results: dict[str, PeriodResult]) -> None:
    """The scan is not vacuous."""
    assert len(results) >= 120


def test_no_payable_result_has_an_open_coverage_or_weak_rule(
    results: dict[str, PeriodResult],
) -> None:
    """Payability never contradicts the report, the issues or the sources."""
    contradictions = [
        ccnl_id
        for ccnl_id, result in results.items()
        if result.is_payable
        and (
            result.capability_report.gaps
            or result.capability_report.unresolved
            or result.issues
            or result.capability_report.caller_supplied
            or _WEAK & set(result.capability_report.rule_sources.values())
        )
    ]
    assert contradictions == []


def test_coverage_axis_is_the_report_status(
    results: dict[str, PeriodResult],
) -> None:
    """Every gap of the report blocks its feature, once per cause.

    The gap is its own blocker unless a missing fact or an issue of the same
    feature already explains it.
    """
    for result in results.values():
        gaps = {gap.feature for gap in result.capability_report.gaps}
        blocked = {b.feature for b in result.blockers if b.code in _CAUSES}
        assert result.assurance.coverage is result.capability_report.status
        assert gaps <= blocked


_PENSION = "pension_fund_contribution"


def _contractual(result: PeriodResult) -> bool:
    """Whether the run owes the contractual contribution of its CCNL.

    Returns:
        True when the pension fund decision has reason ``contractual_only``
        or a fact of the contractual contribution is missing, the category
        of a pay that goes by it included (``pay_category_unknown``).
    """
    return any(
        d.capability == _PENSION and d.reason_code == "contractual_only"
        for d in result.decisions
    ) or any(
        i.code.startswith("contractual_fund_") or i.code == "pay_category_unknown"
        for i in result.issues
    )


def _open_gaps(result: PeriodResult) -> list[str]:
    """Return the gaps of an ordinary run that no known reason explains.

    Returns:
        The features with a gap, less the INPS ones of an undetermined
        minimum base and the pension fund of a contractual contribution.
    """
    explained = set(_INPS) if _minimum_open(result) else set()
    if _contractual(result):
        explained.add(_PENSION)
    return [
        gap.feature
        for gap in result.capability_report.gaps
        if gap.feature not in explained
    ]


def _minimum_open(result: PeriodResult) -> bool:
    """Whether the run leaves its minimum INPS base undetermined.

    Returns:
        True when the run reports the undetermined minimum base issue.
    """
    return any(i.code == _MINIMUM_UNDETERMINED for i in result.issues)


def test_ordinary_runs_have_no_coverage_gap(
    results: dict[str, PeriodResult],
) -> None:
    """No unsupported capability applies to an ordinary month of any CCNL.

    The INPS amounts of a run whose minimum base is undetermined are
    unresolved, and blocked: an agricultural level that leaves the category
    open (art. 7 c. 5 D.L. 463/1983 excludes the operai agricoli only),
    a public level without a sourced day count.  A CCNL that owes its fund a
    contribution for every worker applies the pension fund capability, which
    the catalog marks partial, to a worker not enrolled too.
    """
    gapped = {ccnl_id: _open_gaps(result) for ccnl_id, result in results.items()}
    open_minimum = [r for r in results.values() if _minimum_open(r)]
    assert {k: v for k, v in gapped.items() if v} == {}
    assert all(
        r.assurance.coverage == "complete"
        for r in results.values()
        if not (_minimum_open(r) or _contractual(r))
    )
    assert all(
        {b.feature for b in r.blockers if b.code in _CAUSES} >= _INPS
        for r in open_minimum
    )


def test_every_result_names_its_rulesets(results: dict[str, PeriodResult]) -> None:
    """The CCNL, tax and INPS rulesets of the year are always read.

    A run whose INPS amounts are unresolved (an undetermined minimum base)
    reports them as a gap; it names the INPS ruleset only when another
    executed capability, such as the IVS massimale, read it.
    """
    repo = BundledKnowledgeRepository()
    for ccnl_id, result in results.items():
        ids = {ruleset.id for ruleset in result.rulesets}
        identities = [ruleset.identity for ruleset in result.rulesets]
        assert repo.load_ccnl(ccnl_id).ruleset in identities
        assert any(i.startswith("tax/2026/") for i in ids)
        assert _minimum_open(result) or any(i.startswith("inps/2026/") for i in ids)


def test_no_bundled_result_is_payable_today(
    results: dict[str, PeriodResult],
) -> None:
    """Every run of this minimal request misses at least one fact.

    The request states neither the INAIL rate nor the first employment with
    a pension scheme; which pilot CCNLs a fully stated request can pay is pinned by
    ``tests/integration/italian_payroll_engine/api/test_gate_a_pilots.py``.
    """
    assert not any(result.is_payable for result in results.values())
    assert all(
        any(b.code is BlockerCode.MISSING_FACT for b in result.blockers)
        for result in results.values()
    )


def test_open_limitations_block_where_they_apply(
    results: dict[str, PeriodResult],
) -> None:
    """Each blocking limitation of a run is one blocker, with its totals.

    An ordinary month executes no work-rule capability and no apprenticeship
    path, so only the limitations of every run of a CCNL are recorded: an
    unverified INPS rate, a salary table from a proxy, and the amounts the
    CCNL owes for every worker that the engine does not compute (``owed``:
    health and bilateral funds, provincial elements).  Some CCNLs have none.
    """
    limited = 0
    for result in results.values():
        blocking = [lim.id for lim in result.assurance.limitations if lim.blocks]
        blocked = [
            b.detail for b in result.blockers if b.code is BlockerCode.OPEN_LIMITATION
        ]
        assert blocked == blocking
        totals = [
            b.totals for b in result.blockers if b.code is BlockerCode.OPEN_LIMITATION
        ]
        assert totals == [
            lim.totals for lim in result.assurance.limitations if lim.blocks
        ]
        limited += bool(blocking)
    assert 0 < limited < len(results)
