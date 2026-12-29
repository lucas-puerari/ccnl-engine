"""Complete rule-selection oracles for the sickness variants."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.integration.band.models import SicknessDayBand
from italian_payroll_engine.sickness.integration.models import SicknessRulesChange
from italian_payroll_engine.sickness.variant.rules import (
    with_sickness_in_force,
    with_sickness_variant,
)


def test_a_single_sickness_role_selects_its_entire_rule() -> None:
    """The tessile role, not the general or level rule, determines all pay rates."""
    ccnl = load_ccnl("tessile-smi")
    work = ccnl.work_rules
    assert work is not None
    role, clause = next(iter(work.sickness_rules_by_role.items()))
    selected = with_sickness_variant(ccnl, None, Permanent(), roles=frozenset({role}))
    assert selected.work_rules == work.model_copy(update={"sickness_rules": clause})


def test_sickness_role_takes_priority_over_a_conflicting_level() -> None:
    """Role 100% beats a synthetic level paying 50%, on the same worker."""
    ccnl = load_ccnl("tessile-smi")
    work = ccnl.work_rules
    assert work is not None
    role, clause = next(iter(work.sickness_rules_by_role.items()))
    different = clause.model_copy(update={"carenza_integration_rate": Decimal("0.5")})
    modified = ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={
                    "sickness_rules_by_level": {"L": different},
                }
            )
        }
    )
    selected = with_sickness_variant(
        modified, None, Permanent(), "L", frozenset({role})
    )
    assert selected.work_rules == work.model_copy(
        update={
            "sickness_rules_by_level": {"L": different},
            "sickness_rules": clause,
        }
    )


def test_two_sickness_roles_name_the_entire_error() -> None:
    """Two roles cannot silently take either rule, whatever their rates."""
    ccnl = load_ccnl("tessile-smi")
    work = ccnl.work_rules
    assert work is not None
    role, clause = next(iter(work.sickness_rules_by_role.items()))
    changed = ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={"sickness_rules_by_role": {role: clause, "other": clause}}
            )
        }
    )
    with pytest.raises(InvalidInputError) as raised:
        with_sickness_variant(
            changed, None, Permanent(), roles=frozenset({role, "other"})
        )
    error = raised.value
    assert (str(error), error.field, error.feature, error.code, error.remediation) == (
        "more than one sickness role applies",
        "Employment.roles",
        "sickness",
        "invalid_input",
        "Correct Employment.roles and build the input again.",
    )


def test_an_unmatched_role_does_not_override_a_level() -> None:
    """Level OV1's whole sickness rule wins when there is no role match."""
    ccnl = load_ccnl("commercio-confcommercio")
    work = ccnl.work_rules
    assert work is not None
    expected = work.sickness_rules_by_level["OV1"]
    selected = with_sickness_variant(
        ccnl, WorkerCategory.IMPIEGATO, Permanent(), "OV1", frozenset({"unknown"})
    )
    assert selected.work_rules is not None
    assert selected.work_rules.sickness_rules == expected


def test_dated_role_and_apprentice_category_retain_all_rules() -> None:
    """At month end 0.9 replaces 0.5; earlier 0.5 remains available in changes."""
    ccnl = load_ccnl("tessile-smi")
    work = ccnl.work_rules
    assert work is not None
    original = work.sickness_rules
    assert original is not None
    before = original.model_copy(update={"carenza_integration_rate": Decimal("0.5")})
    after = before.model_copy(update={"carenza_integration_rate": Decimal("0.9")})
    dated = before.model_copy(
        update={
            "changes": (
                SicknessRulesChange(valid_from=date(2026, 12, 11), rules=after),
            )
        }
    )
    modified = ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={
                    "sickness_rules_by_role": {"role": dated},
                    "apprentice_sickness_rules_by_category": {
                        WorkerCategory.OPERAIO: dated
                    },
                }
            )
        }
    )
    selected = with_sickness_in_force(modified, PeriodId(year=2026, month=12))
    assert selected.work_rules == work.model_copy(
        update={
            "sickness_rules_by_role": {"role": after},
            "apprentice_sickness_rules_by_category": {WorkerCategory.OPERAIO: after},
        }
    )


def test_dated_serious_bands_keep_the_prior_rule() -> None:
    """A 0.5 prior serious-day rate remains alongside the 0.9 new rate."""
    ccnl = load_ccnl("tessile-smi")
    work = ccnl.work_rules
    assert work is not None
    original = work.sickness_rules
    assert original is not None
    before = original.model_copy(
        update={
            "serious_day_bands": (
                SicknessDayBand(day_from=1, integration_rate=Decimal("0.5")),
            )
        }
    )
    after = before.model_copy(
        update={
            "serious_day_bands": (
                SicknessDayBand(day_from=1, integration_rate=Decimal("0.9")),
            )
        }
    )
    dated = before.model_copy(
        update={
            "changes": (
                SicknessRulesChange(valid_from=date(2026, 12, 11), rules=after),
            )
        }
    )
    modified = ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={
                    "sickness_rules": dated,
                }
            )
        }
    )
    selected = with_sickness_in_force(modified, PeriodId(year=2026, month=12))
    expected = after.model_copy(
        update={
            "changes": (
                SicknessRulesChange(valid_from=date.min, rules=before),
                *dated.changes,
            )
        }
    )
    assert selected.work_rules == work.model_copy(update={"sickness_rules": expected})


def test_qualified_apprentice_takes_all_the_general_rules() -> None:
    """Qualified track takes general 100% carenza, not apprentice 60%."""
    ccnl = load_ccnl("commercio-confcommercio")
    work = ccnl.work_rules
    assert work is not None
    general = work.sickness_rules
    assert general is not None
    selected = with_sickness_variant(
        ccnl, None, Apprentice(months_elapsed=3, track="revisione_legale_24_mesi")
    )
    assert selected.work_rules == work.model_copy(
        update={
            "sickness_rules": general.model_copy(update={"apprentices_excluded": False})
        }
    )
