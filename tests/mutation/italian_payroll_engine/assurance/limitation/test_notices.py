"""Missing scope facts are advisory and do not widen the blocking scope."""

from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest

from italian_payroll_engine.assurance.limitation.notices import with_scope_notices
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.limitation.models import (
    LimitationFacts,
    LimitationScope,
    LimitationStatus,
    ModelLimitation,
    MonetaryImpact,
)
from italian_payroll_engine.limitation.scope.models import LimitationTrigger

_DAY = date(2026, 8, 1)
_FACTS = LimitationFacts(
    ccnl_id="sample",
    as_of=_DAY,
    contract_type="permanent",
    level_code="C",
    worker_category=None,
    run_kind="regular",
    seniority_months=None,
    applicable=frozenset({"base_salary"}),
)
_LIMIT = ModelLimitation(
    id="sample/rates",
    capability="base_salary",
    variant="rates",
    summary="The other table pays less.",
    monetary_impact=MonetaryImpact.YES,
    rulesets=("sample",),
    source="sample.json",
    remediation="Model the other table.",
)


def test_scope_notices_name_all_missing_facts_without_applying_the_limit() -> None:
    """The notice path, unlike the blocker, relaxes each missing restriction."""
    limit = _LIMIT.model_copy(
        update={
            "applies_when": LimitationScope(
                subsectors=frozenset({"special"}),
                roles=frozenset({"keeper"}),
                hired_by=_DAY,
            )
        }
    )
    notices = with_scope_notices((limit,), _FACTS, (), roles_stated=False)
    assert [(n.fact, n.message) for n in notices] == [
        (
            "subsector",
            "State EmployerProfile.subsector. The other table pays less.",
        ),
        (
            "roles",
            "State Employment.roles. The other table pays less.",
        ),
        (
            "legacy_pay_element",
            (
                "State EmploymentPeriod.started_on or Employment.legacy_pay_element. "
                "The other table pays less."
            ),
        ),
    ]
    assert all(
        not n.blocks and n.status is CalculationStatus.PROVISIONAL for n in notices
    )
    assert all(n.totals == limit.totals for n in notices)
    assert not limit.applies_to(_FACTS)
    assert with_scope_notices((limit,), _FACTS, (), roles_stated=True) == ()
    assert (
        with_scope_notices(
            (limit,), replace(_FACTS, subsector="ordinary"), (), roles_stated=False
        )
        == ()
    )
    known = replace(
        _FACTS, subsector="special", roles=frozenset({"keeper"}), hired_on=_DAY
    )
    assert limit.applies_to(known)
    assert with_scope_notices((limit,), known, (), roles_stated=False) == ()
    assert (
        with_scope_notices(
            (limit,),
            replace(known, hired_on=None, legacy_pay_element=False),
            (),
            roles_stated=False,
        )
        == ()
    )


@pytest.mark.parametrize(
    "scope",
    [
        LimitationScope(),
        LimitationScope(
            subsectors=frozenset({"special"}), effective_from=date(2027, 1, 1)
        ),
        LimitationScope(
            subsectors=frozenset({"special"}), trigger=LimitationTrigger.OUTSIDE_INPUT
        ),
    ],
)
def test_unrelated_or_inactive_scope_has_no_notice(scope: LimitationScope) -> None:
    """A fact is worth asking for only when it can affect the run."""
    limit = _LIMIT.model_copy(update={"applies_when": scope})
    assert with_scope_notices((limit,), _FACTS, (), roles_stated=False) == ()
    closed = limit.model_copy(update={"status": LimitationStatus.RESOLVED})
    assert with_scope_notices((closed,), _FACTS, (), roles_stated=False) == ()


@pytest.mark.parametrize(
    ("scope", "fact"),
    [
        (LimitationScope(subsectors=frozenset({"special"})), "subsector"),
        (LimitationScope(roles=frozenset({"keeper"})), "roles"),
        (LimitationScope(hired_by=_DAY), "legacy_pay_element"),
    ],
)
def test_reuse_existing_fact_issue(scope: LimitationScope, fact: str) -> None:
    """A notice or blocker already asking for the fact keeps its status."""
    limit = _LIMIT.model_copy(update={"applies_when": scope})
    existing = CalculationIssue(
        code="fact_unknown",
        message="The fact is not known.",
        status=CalculationStatus.INCOMPLETE,
        fact=fact,
        capability=limit.capability,
    )
    other = replace(existing, capability="other")
    assert with_scope_notices(
        (limit,), _FACTS, (other, existing), roles_stated=False
    ) == (
        other,
        replace(existing, message="The fact is not known. The other table pays less."),
    )
