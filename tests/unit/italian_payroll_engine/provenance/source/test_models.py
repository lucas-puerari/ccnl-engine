"""Tests for the provenance domain models (source / extraction / chain)."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.provenance.ruleset.models import VerificationStatus
from italian_payroll_engine.provenance.source.extraction.models import (
    BackCalculationStep,
    ExtractionMethod,
    ExtractionTrace,
)
from italian_payroll_engine.provenance.source.models import (
    _KIND_TO_AUTHORITY,
    SourceAuthority,
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_TS = datetime(2026, 1, 1, 0, 0, tzinfo=UTC)
_DATE = date(2026, 1, 1)

_DOC = SourceDocument(
    document_id="gazzetta-123",
    title="Gazzetta Ufficiale",
    kind=SourceKind.GAZZETTA,
    url="https://www.gazzettaufficiale.it",
    pages=("12-14",),
    published_on=date(2025, 11, 22),
)


class TestSourceDocument:
    """SourceDocument casts source-kind strings to the enum."""

    def test_kind_set(self) -> None:
        """SourceKind is stored as the enum value."""
        assert _DOC.kind == SourceKind.GAZZETTA
        assert _DOC.published_on == date(2025, 11, 22)

    def test_defaults(self) -> None:
        """Optional fields default to safe values."""
        doc = SourceDocument(document_id="d", title="T", kind=SourceKind.ALTRO)
        assert doc.url == "unavailable"
        assert doc.pages == ()
        assert doc.jurisdiction == "it"
        assert doc.sha256 is None

    def test_document_hash_is_lowercase_hex_sha256(self) -> None:
        """The hash of the cited file is 64 lowercase hex characters."""
        digest = "ab" * 32
        doc = SourceDocument(
            document_id="d", title="T", kind=SourceKind.ALTRO, sha256=digest
        )
        assert doc.sha256 == digest
        with pytest.raises(ValueError, match="sha256"):
            SourceDocument(
                document_id="d", title="T", kind=SourceKind.ALTRO, sha256="AB" * 32
            )

    @pytest.mark.parametrize(
        ("kind", "expected"),
        [
            (SourceKind.GAZZETTA, SourceAuthority.OFFICIAL),
            (SourceKind.CNEL, SourceAuthority.OFFICIAL),
            (SourceKind.INPS_CIRCOLARE, SourceAuthority.OFFICIAL),
            (SourceKind.LEGGE, SourceAuthority.OFFICIAL),
            (SourceKind.DPR, SourceAuthority.OFFICIAL),
            (SourceKind.DL, SourceAuthority.OFFICIAL),
            (SourceKind.ASSOCIAZIONE, SourceAuthority.SECONDARY),
            (SourceKind.TABELLA_RETRIBUTIVA, SourceAuthority.SECONDARY),
            (SourceKind.RIVISTA, SourceAuthority.SECONDARY),
            (SourceKind.ALTRO, SourceAuthority.SECONDARY),
        ],
    )
    def test_authority_derived_from_kind(
        self, kind: SourceKind, expected: SourceAuthority
    ) -> None:
        """Authority is derived from kind without being stored."""
        doc = SourceDocument(document_id="d", title="T", kind=kind)
        assert doc.authority == expected


class TestSourceLocation:
    """SourceLocation nests the document and a page/section pointer."""

    def test_location(self) -> None:
        """Page and section are accessible; source_document is embedded."""
        loc = SourceLocation(source_document=_DOC, page="12", section="Art. 3")
        assert loc.page == "12"
        assert loc.section == "Art. 3"
        assert loc.source_document.document_id == "gazzetta-123"


class TestExtractionTrace:
    """ExtractionTrace validates method/back_calculation consistency."""

    def test_unverified_default(self) -> None:
        """verification_status defaults to UNVERIFIED."""
        trace = ExtractionTrace(
            method=ExtractionMethod.MANUAL,
            extraction_timestamp=_TS,
            effective_from=_DATE,
        )
        assert trace.verification_status is VerificationStatus.UNVERIFIED
        assert trace.verified_by is None
        assert trace.verified_at is None

    def test_verified_fields(self) -> None:
        """Explicit verification_status and timestamps are stored."""
        verified_at = datetime(2026, 1, 2, 0, 0, tzinfo=UTC)
        trace = ExtractionTrace(
            method=ExtractionMethod.MANUAL,
            extraction_timestamp=_TS,
            effective_from=_DATE,
            verified_by="curator@example.com",
            verified_at=verified_at,
            verification_status=VerificationStatus.VERIFIED,
        )
        assert trace.verification_status is VerificationStatus.VERIFIED
        assert trace.verified_by == "curator@example.com"
        assert trace.verified_at == verified_at

    def test_back_calculation_allowed_for_method(self) -> None:
        """back_calculation steps are accepted when method is BACK_CALCULATION."""
        trace = ExtractionTrace(
            method=ExtractionMethod.BACK_CALCULATION,
            extraction_timestamp=_TS,
            effective_from=_DATE,
            back_calculation=(
                BackCalculationStep(
                    description="conglobate seniority",
                    inputs={"floor": "100", "rate": "0.02"},
                    result=Decimal(102),
                ),
            ),
        )
        assert trace.back_calculation is not None
        assert trace.back_calculation[0].result == Decimal(102)

    def test_back_calculation_without_method_raises(self) -> None:
        """back_calculation steps are rejected when method is not BACK_CALCULATION."""
        with pytest.raises(ValueError, match="back_calculation"):
            ExtractionTrace(
                method=ExtractionMethod.MANUAL,
                extraction_timestamp=_TS,
                effective_from=_DATE,
                back_calculation=(
                    BackCalculationStep(description="x", inputs={}, result=Decimal(1)),
                ),
            )

    def test_ai_method_without_model_raises(self) -> None:
        """method='ai' with model=None raises ValidationError."""
        with pytest.raises(ValueError, match="model"):
            ExtractionTrace(
                method=ExtractionMethod.AI,
                model=None,
                extraction_timestamp=_TS,
                effective_from=_DATE,
            )

    def test_ai_method_with_model_passes(self) -> None:
        """method='ai' with a model identifier is valid."""
        trace = ExtractionTrace(
            method=ExtractionMethod.AI,
            model="claude-opus-5",
            extraction_timestamp=_TS,
            effective_from=_DATE,
        )
        assert trace.model == "claude-opus-5"
        assert trace.method is ExtractionMethod.AI


class TestKindToAuthorityExhaustiveness:
    """_KIND_TO_AUTHORITY must cover every SourceKind member."""

    def test_all_kinds_covered(self) -> None:
        """Every SourceKind has an entry in _KIND_TO_AUTHORITY."""
        assert set(_KIND_TO_AUTHORITY) == set(SourceKind)


class TestRuleProvenance:
    """RuleProvenance composes a location and an extraction trace."""

    def test_complete(self) -> None:
        """All fields are accessible on a fully-populated RuleProvenance."""
        prov = RuleProvenance(
            status=ProvenanceStatus.DERIVED,
            location=SourceLocation(source_document=_DOC, page="12", section="Art. 3"),
            extraction=ExtractionTrace(
                method=ExtractionMethod.MANUAL,
                extraction_timestamp=_TS,
                effective_from=_DATE,
            ),
            note="simplification",
        )
        assert prov.note == "simplification"
        assert prov.location is not None
        assert prov.location.page == "12"
        assert prov.extraction is not None
        assert prov.extraction.method == ExtractionMethod.MANUAL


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
