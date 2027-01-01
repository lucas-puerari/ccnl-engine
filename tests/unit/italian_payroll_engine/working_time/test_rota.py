"""FEDERDAT art. 89: the ferie of a guard by rota (25, 23 or 22 days).

"25 giorni di lavoro quando si applica il sistema 5 + 1 [...] 23 giorni di
lavoro quando si applica il sistema 6 + 1 + 1 [...] 22 giorni di lavoro
quando si applica il sistema 5 + 2" (CCNL 9 luglio 2026, p. 45).
"""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.rota.inputs import Rota, roles_with_rota
from italian_payroll_engine.leave.models import LeaveEntitlementTier
from italian_payroll_engine.working_time.rota.rules import with_rota

_GPG = "vigilanza-privata-federdat-gpg"


@pytest.mark.parametrize(
    ("rota", "days"),
    [
        (None, "25"),
        (Rota.FIVE_ONE, "25"),
        (Rota.SIX_ONE_ONE, "23"),
        (Rota.FIVE_TWO, "22"),
    ],
)
def test_the_ferie_of_the_rota(rota: Rota | None, days: str) -> None:
    """The days of a year of the rota; the 25 of 5+1 when unstated."""
    leave = with_rota(load_ccnl(_GPG), rota).work_rules.leave_rules  # type: ignore[union-attr]
    assert leave is not None
    assert leave.default_annual_days == Decimal(days)


def test_a_ccnl_without_rota_days_is_unchanged() -> None:
    """A CCNL that sets no days by rota keeps its own."""
    ccnl = load_ccnl("commercio-confcommercio")

    assert with_rota(ccnl, Rota.SIX_ONE_ONE) is ccnl


def test_rota_days_exclude_seniority_tiers() -> None:
    """Days by rota and seniority tiers are two rules of the same days."""
    leave = load_ccnl(_GPG).work_rules.leave_rules  # type: ignore[union-attr]
    assert leave is not None
    tier = LeaveEntitlementTier(service_months_min=0, annual_days=Decimal(25))
    with pytest.raises(ValidationError, match="rota_annual_days"):
        leave.model_validate({**leave.model_dump(), "entitlement_tiers": [tier]})


@pytest.mark.parametrize(
    ("roles", "rota", "held"),
    [
        (None, None, None),
        (None, Rota.FIVE_TWO, None),
        (frozenset({"centrale_bc"}), None, frozenset({"centrale_bc"})),
        (None, Rota.FIVE_ONE, frozenset({"rota_5_1"})),
        (None, Rota.SIX_ONE_ONE, frozenset({"rota_6_1_1"})),
        (
            frozenset({"centrale_bc"}),
            Rota.FIVE_ONE,
            frozenset({"centrale_bc", "rota_5_1"}),
        ),
    ],
)
def test_the_rota_of_a_guard_is_one_of_its_roles(
    roles: frozenset[str] | None, rota: Rota | None, held: frozenset[str] | None
) -> None:
    """5+1 and 6+1+1 say who the worker is; 5+2 is of the offices too."""
    assert roles_with_rota(roles, rota) == held


@pytest.mark.parametrize("missing", ["work_rules", "leave_rules"])
def test_a_ccnl_without_leave_rules_is_unchanged(missing: str) -> None:
    """A stated rota has nothing to swap."""
    ccnl = load_ccnl(_GPG)
    rules = ccnl.work_rules
    assert rules is not None
    work = (
        None
        if missing == "work_rules"
        else rules.model_copy(update={"leave_rules": None})
    )
    bare = ccnl.model_copy(update={"work_rules": work})

    assert with_rota(bare, Rota.SIX_ONE_ONE) is bare


def test_the_ferie_of_the_rota_cite_their_own_source() -> None:
    """The provenance of the days of the rota replaces that of the default."""
    ccnl = load_ccnl(_GPG)
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.leave_rules is not None
    (row,) = (
        r
        for r in ccnl.work_rules.leave_rules.rota_annual_days
        if r.rota is Rota.SIX_ONE_ONE
    )
    marked = row.model_copy(
        update={"provenance": row.provenance.model_copy(update={"note": "rota"})}
    )
    rows = tuple(
        marked if r is row else r for r in ccnl.work_rules.leave_rules.rota_annual_days
    )
    leave = ccnl.work_rules.leave_rules.model_copy(update={"rota_annual_days": rows})
    rules = ccnl.work_rules.model_copy(update={"leave_rules": leave})

    swapped = with_rota(
        ccnl.model_copy(update={"work_rules": rules}), Rota.SIX_ONE_ONE
    ).work_rules

    assert swapped is not None
    assert swapped.leave_rules is not None
    assert swapped.leave_rules.provenance == marked.provenance
