"""Authority of a source, steps of an extraction and status of a rule."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.provenance.source.extraction.models import (
    BackCalculationStep,
    ExtractionMethod,
    ExtractionTrace,
)
from italian_payroll_engine.provenance.source.models import (
    SourceAuthority,
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_AT = datetime(2026, 1, 5, tzinfo=UTC)
_STEP = BackCalculationStep(description="net of VAT", result=Decimal(1))


def _document(kind: SourceKind) -> SourceDocument:
    return SourceDocument(document_id="d", title="t", kind=kind)


_LOCATION = SourceLocation(source_document=_document(SourceKind.LEGGE))


@pytest.mark.parametrize(
    ("kind", "authority"),
    [
        (SourceKind.GAZZETTA, SourceAuthority.OFFICIAL),
        (SourceKind.INPS_CIRCOLARE, SourceAuthority.OFFICIAL),
        (SourceKind.AMMINISTRAZIONE, SourceAuthority.OFFICIAL),
        (SourceKind.ASSOCIAZIONE, SourceAuthority.SECONDARY),
        (SourceKind.RIVISTA, SourceAuthority.SECONDARY),
    ],
)
def test_the_authority_of_a_document_follows_its_kind(
    kind: SourceKind, authority: SourceAuthority
) -> None:
    """A publication of the State or of an office is official, the rest is not."""
    assert _document(kind).authority is authority


def test_the_inputs_of_a_step_cannot_be_changed() -> None:
    """The mapping is frozen after construction, its content kept."""
    step = BackCalculationStep(
        description="base", inputs={"base": Decimal(100)}, result=Decimal(1)
    )

    assert dict(step.inputs) == {"base": Decimal(100)}
    with pytest.raises(TypeError):
        step.inputs["base"] = Decimal(2)  # type: ignore[index]


def _trace(method: ExtractionMethod, **fields: object) -> ExtractionTrace:
    return ExtractionTrace.model_validate({
        "method": method,
        "extraction_timestamp": _AT,
        **fields,
    })


def test_an_ai_extraction_names_its_model() -> None:
    """A person needs none."""
    with pytest.raises(ValidationError, match="set model="):
        _trace(ExtractionMethod.AI)

    assert _trace(ExtractionMethod.AI, model="m").model == "m"


def test_back_calculation_steps_belong_to_that_method() -> None:
    """Another method with steps is refused."""
    with pytest.raises(ValidationError, match="method='back_calculation'"):
        _trace(ExtractionMethod.IMPORT, back_calculation=(_STEP,))

    kept = _trace(ExtractionMethod.BACK_CALCULATION, back_calculation=(_STEP,))
    assert kept.back_calculation == (_STEP,)


def test_the_statuses_rank_from_verified_to_missing() -> None:
    """0 for verified up to 3 for missing."""
    statuses = (
        ProvenanceStatus.VERIFIED,
        ProvenanceStatus.DERIVED,
        ProvenanceStatus.ASSUMED,
        ProvenanceStatus.MISSING,
    )

    assert [status.rank for status in statuses] == [0, 1, 2, 3]


def _refusal(**fields: object) -> str:
    with pytest.raises(ValidationError) as caught:
        RuleProvenance.model_validate(fields)
    (error,) = caught.value.errors()
    assert error["type"] == "value_error"
    return error["msg"]


@pytest.mark.parametrize(
    "status", [ProvenanceStatus.VERIFIED, ProvenanceStatus.DERIVED]
)
def test_a_verified_or_derived_rule_cites_its_place(status: ProvenanceStatus) -> None:
    """Without a location there is nothing to check it against."""
    assert "requires a source location" in _refusal(status=status)


def test_a_missing_rule_cites_nothing() -> None:
    """No source backs it."""
    message = _refusal(status=ProvenanceStatus.MISSING, location=_LOCATION)

    assert "cannot cite" in message
    assert RuleProvenance(status=ProvenanceStatus.MISSING).location is None


@pytest.mark.parametrize(
    "reviewer", [{}, {"verified_by": "reviewer"}, {"verified_at": _AT}]
)
def test_a_verified_rule_states_who_checked_it_and_when(
    reviewer: dict[str, object],
) -> None:
    """Both, not one of the two."""
    extraction = _trace(ExtractionMethod.IMPORT, **reviewer)

    message = _refusal(
        status=ProvenanceStatus.VERIFIED, location=_LOCATION, extraction=extraction
    )

    assert "verified_by and verified_at" in message
