"""The leave rule records read by a run."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.capability.rule.leave.services import (
    _leave_rules,
    _provenance,
    _termination_leave_rules,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.leave.accrual.ferie.models import FerieAccrual
from italian_payroll_engine.leave.hours.models import PeriodHours
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.settlement.basis.models import LeaveTermination
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.types import present
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CCNL = load_ccnl("portieri-fabbricati-confedilizia")
_RECORD = RuleProvenance(status=ProvenanceStatus.MISSING, note="source pending")
_PREFIX = "custom:work_rules.leave_rules"


def _ctx(
    *, rules: LeaveRules | None = None, work: bool = True, named: bool = True
) -> RunContext:
    """Build a context with the requested rules.

    Returns:
        A context containing the modified agreement.
    """
    identity = (
        present(_CCNL.ruleset).model_copy(update={"id": "custom"}) if named else None
    )
    work_rules = (
        present(_CCNL.work_rules).model_copy(update={"leave_rules": rules})
        if work
        else None
    )
    ccnl = _CCNL.model_copy(update={"ruleset": identity, "work_rules": work_rules})
    return cast("RunContext", SimpleNamespace(contract=SimpleNamespace(ccnl=ccnl)))


def test_leave_rules_include_each_present_block_and_its_record() -> None:
    """The root, ferie and period-hours clauses have distinct rule paths."""
    rules = LeaveRules(
        default_annual_days=Decimal(20),
        provenance=_RECORD,
        ferie_accrual=FerieAccrual(provenance=_RECORD),
        period_hours=PeriodHours(provenance=_RECORD),
    )
    assert _leave_rules(_ctx(rules=rules)) == (
        (_PREFIX, _RECORD),
        (f"{_PREFIX}.ferie_accrual", _RECORD),
        (f"{_PREFIX}.period_hours", _RECORD),
    )


@pytest.mark.parametrize("work", [False, True])
def test_absent_leave_rules_still_have_a_path(work: bool) -> None:
    """Missing work or leave rules return the root without a record."""
    assert _leave_rules(_ctx(work=work)) == ((_PREFIX, None),)


def test_rol_ramp_keeps_its_own_rule_path_and_source() -> None:
    """Commercio reports ROL and its ramp, but no ramp for ex-festivita."""
    request = period(commercio_l4(), 1).calculation_request()
    ctx = build_context(request, bundled_repository(), bundled_policies())
    work = present(ctx.contract.ccnl.work_rules)
    rules = present(work.leave_rules)
    permits = {str(permit.bucket): permit for permit in rules.permits}
    prefix = "ccnl/commercio-confcommercio:work_rules.leave_rules.permits"
    assert tuple(
        (name, record) for name, record in _leave_rules(ctx) if name.startswith(prefix)
    ) == (
        (f"{prefix}[ex_festivita]", permits["ex_festivita"].provenance),
        (f"{prefix}[rol]", permits["rol"].provenance),
        (f"{prefix}[rol].ramp", present(permits["rol"].ramp).provenance),
    )


def test_leave_rules_fall_back_to_agreement_id() -> None:
    """An agreement without a ruleset uses its CCNL identifier."""
    assert _leave_rules(_ctx(named=False)) == (
        ("ccnl/portieri-fabbricati-confedilizia:work_rules.leave_rules", None),
    )


def test_termination_includes_the_basis_record() -> None:
    """The termination basis is reported in addition to the root."""
    rules = LeaveRules(
        default_annual_days=Decimal(20),
        termination=LeaveTermination(permits_hourly=True, provenance=_RECORD),
    )
    assert _termination_leave_rules(_ctx(rules=rules)) == (
        (_PREFIX, None),
        (f"{_PREFIX}.termination", _RECORD),
    )


@pytest.mark.parametrize("work", [False, True])
def test_termination_without_rules_has_no_basis_record(work: bool) -> None:
    """An absent rule set still names the termination basis."""
    assert _termination_leave_rules(_ctx(work=work)) == (
        (_PREFIX, None),
        (f"{_PREFIX}.termination", None),
    )


def test_termination_without_basis_has_no_record() -> None:
    """A leave rule with no termination basis names an unrecorded basis."""
    rules = LeaveRules(default_annual_days=Decimal(20))
    assert _termination_leave_rules(_ctx(rules=rules)) == (
        (_PREFIX, None),
        (f"{_PREFIX}.termination", None),
    )


def test_termination_falls_back_to_agreement_id() -> None:
    """Both paths use the fallback when the agreement has no ruleset."""
    prefix = "ccnl/portieri-fabbricati-confedilizia:work_rules.leave_rules"
    assert _termination_leave_rules(_ctx(named=False)) == (
        (prefix, None),
        (f"{prefix}.termination", None),
    )


def test_provenance_of_an_object_without_a_record() -> None:
    """The helper accepts any object, including one without provenance."""
    assert _provenance(object()) is None
