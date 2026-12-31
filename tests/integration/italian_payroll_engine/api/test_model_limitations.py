"""Model limitations through the public API: recorded where they apply only.

A known simplification is recorded in ``assurance.limitations`` on the runs
its predicate selects, and an open one with a monetary impact blocks the
amounts with an ``open_limitation`` blocker.  The same CCNL and level
without the triggering fact carries no such limitation.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.agreement.coverage.models import CoverageNote
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.rules import _level_chain
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.results import BlockerCode

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_ENGINE = PayrollEngine.bundled()
_MIDPOINT = "legno-arredamento-federlegno/apprenticeship_midpoint_components"
_APPRENTICE_SENIORITY = "apprentice_seniority"
_PULIZIA = "pulizia-artigianato-confartigianato"
_PULIZIA_OVERTIME = f"{_PULIZIA}/overtime_weekly_threshold"


def _run(
    slug: str,
    level: str,
    contract_type: Apprentice | Permanent,
    *,
    seniority: int | None = None,
    facts: PeriodFacts | None = None,
    engine: PayrollEngine | None = None,
) -> PeriodResult:
    return (engine or _ENGINE).calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id=slug,
                level_code=level,
                contract_type=contract_type,
                seniority=None
                if seniority is None
                else SeniorityFact(
                    seniority, date(2026, 6, 1), SenioritySource.PAYSLIP
                ),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=facts or PeriodFacts(),
        )
    )


def _ids(result: PeriodResult) -> set[str]:
    return {limitation.id for limitation in result.assurance.limitations}


def test_resolved_contract_entry_does_not_appear_in_assurance() -> None:
    """The closed entry stays in the contract but not in an applicable run."""
    slug = "autostrade-trafori"
    entry = f"{slug}/apprenticeship_full_pay_passthrough"
    assert entry in {lim.id for lim in load_ccnl(slug).limitations}
    result = _run(slug, "C", Permanent())
    assert entry not in _ids(result)
    assert all(blocker.detail != entry for blocker in result.blockers)


def test_sourced_midpoint_period_has_no_component_limitation() -> None:
    """A sourced third-period midpoint does not block the calculated pay."""
    result = _run("legno-arredamento-federlegno", "AE3", Apprentice(months_elapsed=30))
    assert _MIDPOINT not in _ids(result)
    assert all(b.detail != _MIDPOINT for b in result.blockers)


@pytest.mark.parametrize(
    "contract_type", [Apprentice(months_elapsed=6), Permanent()], ids=str
)
def test_midpoint_limitation_needs_the_midpoint_period(
    contract_type: Apprentice | Permanent,
) -> None:
    """Another period, or a permanent worker of the same level, is not affected."""
    result = _run("legno-arredamento-federlegno", "AE3", contract_type)
    assert _MIDPOINT not in _ids(result)
    assert all(b.detail != _MIDPOINT for b in result.blockers)


@pytest.mark.parametrize("seniority", [120, 0])
def test_apprentice_takes_the_level_increments_by_decision(seniority: int) -> None:
    """Where the text is silent the apprentice accrues the level increments.

    Maintainer decision of 2026-12-05: Ceramica apprentices are paid the
    increments of their level, so no apprentice seniority limitation is kept.
    """
    result = _run(
        "ceramica-industria-confindustria",
        "B2",
        Apprentice(months_elapsed=1, track="qualificazione_professionale"),
        seniority=seniority,
    )
    limitation_id = f"ceramica-industria-confindustria/{_APPRENTICE_SENIORITY}"
    assert limitation_id not in _ids(result)
    assert all(b.detail != limitation_id for b in result.blockers)


def test_sourced_apprentice_amount_records_no_limitation() -> None:
    """A CCNL with an apprentice amount has its apprentice rule modelled."""
    result = _run(
        "acconciatura-estetica-confartigianato",
        "3",
        Apprentice(months_elapsed=1, track="gruppo_1"),
        seniority=120,
    )
    assert not any(i.endswith(_APPRENTICE_SENIORITY) for i in _ids(result))


def test_apprentice_without_seniority_is_a_missing_fact() -> None:
    """Without the seniority the simplification cannot be ruled out.

    The level pays increments, so whether the apprentice has matured any
    is a fact: the run names it as missing instead of hiding the
    limitation behind a count of zero.
    """
    result = _run(
        "acconciatura-estetica-confartigianato",
        "3",
        Apprentice(months_elapsed=1, track="gruppo_1"),
    )
    assert (BlockerCode.MISSING_FACT, "seniority", "seniority") in {
        (b.code, b.feature, b.detail) for b in result.blockers
    }
    assert not result.is_payable


def test_apprentice_seniority_without_level_series_is_kept() -> None:
    """A level series with no value at the date cannot show the amounts equal.

    Grafica level C2 has no increment value in June 2026; with the apprentice
    amount left out the CCNL limitation is kept.
    """
    ccnl = load_ccnl("grafica-editoria-aieg")
    increments = ccnl.parameters.seniority_increments.model_copy(
        update={"apprentice_amount": None}
    )
    parameters = ccnl.parameters.model_copy(update={"seniority_increments": increments})
    unsourced = ccnl.model_copy(update={"parameters": parameters})
    (level,) = (lv for lv in unsourced.levels if lv.code == "C2")
    chain = _level_chain(
        unsourced,
        level,
        3,
        frozenset(),
        date(2026, 6, 1),
        is_apprentice=True,
        seniority_months=120,
    )

    assert chain.limitations == (f"grafica-editoria-aieg/{_APPRENTICE_SENIORITY}",)


_PCT_UNDECLARED = "apprenticeship_pct_undeclared_components"


@pytest.mark.parametrize(
    ("slug", "level", "contract_type"),
    [
        ("energia-petrolio-confindustria", "4-2", Apprentice(months_elapsed=0)),
        ("alimentaristi-cooperative-e016", "4", Permanent()),
    ],
    ids=["declared-flags", "not-apprentice"],
)
def test_declared_flags_record_no_reduction_limitation(
    slug: str, level: str, contract_type: Apprentice | Permanent
) -> None:
    """Declared flags, or a worker who is not an apprentice, are not affected."""
    result = _run(slug, level, contract_type, seniority=0)
    assert _PCT_UNDECLARED not in _ids(result)


class _OvertimeLimited(BundledKnowledgeRepository):
    """The bundle with an overtime limitation declared on Pulizia artigianato."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Return the CCNL, Pulizia artigianato with the extra note.

        Returns:
            The CCNL with slug ``ccnl_id``.
        """
        ccnl = super().load_ccnl(ccnl_id)
        if ccnl_id != _PULIZIA:
            return ccnl
        note = CoverageNote.model_validate({
            "kind": "simplification",
            "text": "An overtime rule the engine leaves out.",
            "capability": "overtime",
            "monetary_impact": "unknown",
            "limitation": {
                "variant": "overtime_weekly_threshold",
                "remediation": "Model it.",
            },
        })
        notes = (*ccnl.coverage.notes, note)
        coverage = ccnl.coverage.model_copy(update={"notes": notes})
        return ccnl.model_copy(update={"coverage": coverage})


def test_overtime_limitation_needs_overtime() -> None:
    """A work-rule limitation concerns only the runs that execute the capability."""
    engine = PayrollEngine(repository=_OvertimeLimited())
    ordinary = _run(_PULIZIA, "3", Permanent(), engine=engine)
    overtime = _run(
        _PULIZIA,
        "3",
        Permanent(),
        facts=PeriodFacts(
            events=(
                OvertimeEvent(
                    event_date=date(2026, 6, 10),
                    hours=Decimal(2),
                    hourly_rate=Decimal(12),
                ),
            )
        ),
        engine=engine,
    )
    assert _PULIZIA_OVERTIME not in _ids(ordinary)
    assert _PULIZIA_OVERTIME in _ids(overtime)
