"""Engine limitation loader: the bundled file and the rejected documents."""

from __future__ import annotations

from typing import Any
from unittest.mock import patch

import pytest

import italian_payroll_engine.limitation.loaders as _loader_mod
from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.limitation.loaders import (
    load_engine_limitations,
    parse_engine_limitations,
)
from italian_payroll_engine.limitation.scope.models import LimitationTrigger

_ENTRY: dict[str, Any] = {
    "id": "engine_path",
    "capability": "base_salary",
    "variant": "engine_path",
    "summary": "what differs",
    "monetary_impact": "yes",
    "rulesets": ["ccnl-a"],
    "applies_when": {"trigger": "path"},
    "source": "module",
    "remediation": "fix it",
}


def test_bundled_engine_limitations_are_path_triggered() -> None:
    """Every engine limitation is recorded when its code path is taken.

    The open ones block the runs they apply to; a resolved one no longer
    does.
    """
    limitations = load_engine_limitations()
    blocking = {lim.id for lim in limitations if lim.blocks}
    assert blocking == {
        "provisional_ruleset",
        "provisional_inps_ruleset",
        "parental_income_condition",
    }
    assert {lim.id for lim in limitations} - blocking == {
        "sunday_holiday_ccnl_clause",
        "sickness_cumulation_window",
        "cassa_edile_net_without_work",
        "parental_hourly_ccnl_rule",
        "sickness_cumulation_equity",
        "dual_apprenticeship_contributions",
        "dual_final_settlement_hours",
        "inps_minimum_base_exempt_category",
        "inps_minimum_extra_month",
        "apprenticeship_midpoint_allowances",
        "apprenticeship_pct_undeclared_components",
        "apprentice_seniority_simplified",
        "una_tantum_readings",
        "sickness_inps_daily_base",
        "notice_indemnity_tfr",
        "notice_indemnity_extra_months",
        "notice_indemnity_partial",
        "personal_withholding_same_kind",
        "arrears_unused_deductions",
        "extraordinary_leave_daily_base",
        "naspi_dismissal_exceptions",
        "sickness_agricultural_fixed_term_days",
        "tfr_compensation_apprentice_guarantee_fund",
        "maternity_daily_base",
        "paternity_daily_base",
        "gender_violence_daily_base",
        "parental_daily_base",
        "notice_indemnity_day_measure",
        "disability_permit_tfr",
        "mid_month_level_change",
        "parental_month_split",
        "parental_extra_month_share",
        "pension_extra_deduction_first_employed",
    }
    assert all(
        lim.applies_when.trigger is LimitationTrigger.PATH for lim in limitations
    )


@pytest.mark.parametrize(
    ("document", "match"),
    [
        ([], "expected an object"),
        ({"schema_version": 2, "limitations": []}, "expected an object"),
        ({"schema_version": 1, "limitations": {}}, "must be a list"),
        ({"schema_version": 1, "limitations": [{"id": "x"}]}, "invalid entry"),
        ({"schema_version": 1, "limitations": [_ENTRY, _ENTRY]}, "declared twice"),
    ],
)
def test_malformed_documents_are_rejected(document: object, match: str) -> None:
    """A malformed document is a data integrity error."""
    with pytest.raises(DataIntegrityError, match=match):
        parse_engine_limitations(document)


def test_unreadable_file_is_a_data_error() -> None:
    """A missing file is a data integrity error, not a crash."""
    _loader_mod._load_cached.cache_clear()
    try:
        with (
            patch.object(_loader_mod, "read_resource", side_effect=FileNotFoundError),
            pytest.raises(DataIntegrityError, match="cannot read"),
        ):
            load_engine_limitations()
    finally:
        _loader_mod._load_cached.cache_clear()
