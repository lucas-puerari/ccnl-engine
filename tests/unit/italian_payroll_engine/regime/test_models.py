"""Signing window validation for tax regimes."""

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.regime.models import (
    PreferentialTaxRegime,
    _check_signing_order,
)


def test_reversed_signing_window_identifies_both_dates() -> None:
    """The error identifies the reversed endpoints of the signing window."""
    with pytest.raises(ValueError, match="agreements_signed_from") as exc_info:
        _check_signing_order(date(2026, 2, 1), date(2026, 1, 1))

    assert str(exc_info.value) == (
        "agreements_signed_from 2026-02-01 is after agreements_signed_until 2026-01-01"
    )


_SOURCE = SourceLocation(
    source_document=SourceDocument(
        document_id="law", title="Law", kind=SourceKind.LEGGE
    )
)


def _regime(**changes: object) -> PreferentialTaxRegime:
    fields: dict[str, object] = {
        "regime_id": "test",
        "eligible_kinds": frozenset({"contract_renewal_earning"}),
        "valid_from_year": 2026,
        "valid_until_year": 2026,
        "flat_tax_rate": Decimal("0.05"),
        "source": _SOURCE,
        "source_status": ProvenanceStatus.DERIVED,
    }
    return PreferentialTaxRegime.model_validate(fields | changes)


@pytest.mark.parametrize("status", [ProvenanceStatus.DERIVED, ProvenanceStatus.ASSUMED])
def test_a_cited_and_unreviewed_status_is_accepted(status: ProvenanceStatus) -> None:
    """A regime cites its source and records no reviewer."""
    assert _regime(source_status=status).source_status is status


@pytest.mark.parametrize(
    "status", [ProvenanceStatus.MISSING, ProvenanceStatus.VERIFIED]
)
def test_any_other_status_is_refused(status: ProvenanceStatus) -> None:
    """A missing source or a review is not a regime status."""
    with pytest.raises(ValidationError) as refused:
        _regime(source_status=status)

    assert [e["msg"] for e in refused.value.errors()] == [
        (
            f"Value error, source_status {status.value!r} is not allowed: a regime "
            "cites its source and records no reviewer, so it is 'derived' or 'assumed'"
        )
    ]


def test_validity_cannot_end_before_it_starts() -> None:
    """A single year is allowed (the builder), the year before is not."""
    with pytest.raises(
        ValidationError, match="valid_from_year 2027 is after valid_until_year 2026"
    ):
        _regime(valid_from_year=2027)


@pytest.mark.parametrize(
    ("field", "value"),
    [("income_ceiling", Decimal(33000)), ("income_reference_year", 2025)],
)
def test_ceiling_and_reference_year_go_together(field: str, value: object) -> None:
    """Either one alone is refused."""
    with pytest.raises(ValidationError, match="income_reference_year must be set"):
        _regime(**{field: value})


def test_ceiling_with_its_reference_year_is_accepted() -> None:
    """Both together are a complete income requirement."""
    regime = _regime(income_ceiling=Decimal(33000), income_reference_year=2025)
    assert (regime.income_ceiling, regime.income_reference_year) == (
        Decimal(33000),
        2025,
    )


@pytest.mark.parametrize("field", ["agreements_signed_from", "agreements_signed_until"])
def test_the_two_signing_dates_go_together(field: str) -> None:
    """A window with one end is refused."""
    with pytest.raises(ValidationError, match="agreements_signed_until go together"):
        _regime(**{field: date(2025, 1, 1)})


@pytest.mark.parametrize(
    ("signed_on", "qualifies"),
    [
        (date(2024, 12, 31), False),
        (date(2025, 1, 1), True),
        (date(2025, 6, 1), True),
        (date(2025, 12, 31), True),
        (date(2026, 1, 1), False),
    ],
)
def test_signing_window_includes_both_bounds(signed_on: date, qualifies: bool) -> None:
    """Only dates in the inclusive signing window qualify."""
    regime = _regime(
        agreements_signed_from=date(2025, 1, 1),
        agreements_signed_until=date(2025, 12, 31),
    )
    assert regime.signed_within_window(signed_on) is qualifies


def test_no_signing_window_accepts_any_date() -> None:
    """A regime without a signing window does not restrict signing dates."""
    assert _regime().signed_within_window(date(1900, 1, 1)) is True


def test_a_signing_window_of_one_day_is_accepted_and_a_reversed_one_not() -> None:
    """The order of the two dates is checked once both are set."""
    day = date(2025, 1, 2)
    assert _regime(
        agreements_signed_from=day, agreements_signed_until=day
    ).has_signing_window
    with pytest.raises(ValidationError, match="is after agreements_signed_until"):
        _regime(agreements_signed_from=day, agreements_signed_until=date(2025, 1, 1))
