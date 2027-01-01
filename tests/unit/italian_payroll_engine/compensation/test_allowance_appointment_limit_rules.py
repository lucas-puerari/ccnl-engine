"""Appointment selection and ten-month calendar boundary regression cases."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.allowance.term.models import AppointmentLimit
from italian_payroll_engine.compensation.allowance.term.rules import (
    appointment_share,
    fixed_term_share,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)


@pytest.mark.parametrize(
    ("hire", "month", "share"),
    [
        (None, 8, "0"),
        (date(2025, 11, 1), 8, "1"),
        (date(2025, 11, 1), 9, "0"),
        (date(2025, 11, 15), 9, str(Decimal(14) / 30)),
        (date(2025, 11, 15), 10, "0"),
        (date(2025, 11, 1), 11, "1"),
        (date(2026, 1, 1), 10, "1"),
        (date(2026, 1, 1), 11, "1"),
    ],
)
def test_appointment_year_boundary(hire: date | None, month: int, share: str) -> None:
    """Ten months each November year, with a thirtieth per remaining day."""
    rule = AppointmentLimit(
        role="didactic",
        months=10,
        year_start_month=11,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )
    assert appointment_share(rule, hire, date(2026, month, 1)) == Decimal(share)


@pytest.mark.parametrize(
    ("fixed", "permanent_only", "old_role", "roles", "limited", "expected"),
    [
        (False, True, None, frozenset(), False, "1"),
        (True, True, None, frozenset(), False, "0"),
        (True, False, "annual", frozenset(), False, "0"),
        (True, False, "annual", frozenset({"annual"}), False, "1"),
        (True, False, None, frozenset(), False, "0"),
        (True, False, None, frozenset({"annual"}), False, "1"),
        (True, False, None, frozenset({"didactic"}), False, "1"),
        (True, False, None, frozenset({"didactic"}), True, "0"),
    ],
)
def test_only_eligible_appointment_is_paid(
    fixed: bool,
    permanent_only: bool,
    old_role: str | None,
    roles: frozenset[str],
    limited: bool,
    expected: str,
) -> None:
    """The limit affects its named role, never the permanent worker."""
    limit = AppointmentLimit(
        role="didactic",
        months=10,
        year_start_month=11,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )
    allowance = Allowance.model_construct(
        code="sample",
        description="sample",
        monthly=TimeSeries.model_construct(periods=()),
        permanent_only=permanent_only,
        fixed_term_role=old_role,
        fixed_term_roles=("annual", "didactic") if old_role is None else (),
        fixed_term_limit=limit if limited else None,
    )
    assert fixed_term_share(
        allowance, fixed, roles, date(2025, 11, 1), date(2026, 9, 1)
    ) == Decimal(expected)
