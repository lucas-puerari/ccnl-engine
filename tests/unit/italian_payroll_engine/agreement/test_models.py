"""Diagnostics for cross-field agreement validation."""

from typing import Any

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.models import CCNL
from tests.unit.italian_payroll_engine.builders import make_ccnl_dict


def _error(data: dict[str, Any]) -> str:
    with pytest.raises(ValidationError) as exc:
        CCNL.model_validate(data)
    return str(exc.value.errors()[0]["ctx"]["error"])


def test_unknown_track_identifies_name_and_agreement() -> None:
    """A failed lookup identifies both the track and agreement."""
    ccnl = CCNL.model_validate(make_ccnl_dict())
    with pytest.raises(ValueError, match="no apprenticeship track") as exc:
        ccnl.apprenticeship_track_named("missing")
    assert str(exc.value) == "no apprenticeship track named 'missing' in CCNL 'test'"


def test_duplicate_track_names_diagnostic() -> None:
    """The duplicate-name diagnostic includes the names."""
    data = make_ccnl_dict()
    data["apprenticeship"].append(dict(data["apprenticeship"][0]))
    assert (
        _error(data)
        == "apprenticeship track names must be unique, got: ['standard', 'standard']"
    )


def test_unknown_destination_diagnostic() -> None:
    """The diagnostic identifies the track and unknown destination."""
    data = make_ccnl_dict()
    data["apprenticeship"][0]["destination_levels"] = ["9"]
    assert (
        _error(data) == "apprenticeship track 'standard' references "
        "destination level '9' which does not exist"
    )


def test_unknown_reference_diagnostic() -> None:
    """The diagnostic identifies the track and unknown reference."""
    data = make_ccnl_dict()
    data["apprenticeship"][0]["reference_level"] = "9"
    assert (
        _error(data) == "apprenticeship track 'standard' references "
        "reference_level '9' which does not exist"
    )


def test_unknown_limitation_level_diagnostic() -> None:
    """The diagnostic identifies the limitation and unknown levels."""
    data = make_ccnl_dict()
    data["coverage"]["notes"] = [
        {
            "kind": "simplification",
            "text": "a band is missing",
            "capability": "base_salary",
            "monetary_impact": "yes",
            "limitation": {
                "variant": "missing_band",
                "applies_when": {"levels": ["9"]},
                "remediation": "model the band",
            },
        }
    ]
    assert _error(data) == "limitation 'missing_band' names unknown levels ['9']"


def test_undeclared_divergence_diagnostic() -> None:
    """The diagnostic identifies the review and undeclared limitation."""
    data = make_ccnl_dict()
    data["verification"] = {
        "reviews": [
            {
                "id": "r1",
                "date": "2026-10-15",
                "reviewer": "reviewer",
                "reviewer_kind": "ai",
                "scope": "cost table",
                "outcome": "flagged",
                "divergences": [
                    {
                        "subject": "rate",
                        "cause": "unknown",
                        "evidence": "source",
                        "decision": "source_context_missing",
                        "limitation": "undeclared",
                    }
                ],
            }
        ]
    }
    assert (
        _error(data)
        == "divergence of review 'r1' names the undeclared limitation 'undeclared'"
    )


def test_missing_seniority_provenance_diagnostic() -> None:
    """The diagnostic names the missing seniority provenance."""
    data = make_ccnl_dict()
    del data["parameters"]["seniority_increments"]["provenance"]
    assert _error(data) == "seniority_increments.provenance is required"


def test_missing_additional_months_provenance_diagnostic() -> None:
    """The diagnostic identifies the period without provenance."""
    data = make_ccnl_dict()
    del data["parameters"]["additional_months"]["periods"][0]["provenance"]
    assert _error(data) == "additional_months.periods[0].provenance is required"
