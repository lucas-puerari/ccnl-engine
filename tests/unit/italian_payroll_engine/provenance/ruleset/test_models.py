"""Tests for the shared ruleset provenance model (metadata/domain/rules.py)."""

import hashlib
from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.provenance.ruleset.models import (
    RulesetIdentity,
    SourceType,
    source_hash,
)


def _identity(**overrides: object) -> RulesetIdentity:
    block: dict[str, object] = {
        "id": "ccnl/metalmeccanico-federmeccanica",
        "version": "2026.1",
        "effective_from": "2025-01-01",
        "effective_until": None,
        "published_at": "2026-09-07",
        "source": "https://example.com/ccnl",
        "source_type": "official_primary",
        "source_hash": "0" * 64,
    }
    block.update(overrides)
    return RulesetIdentity.model_validate(block)


class TestSourceHash:
    """Stable, self-referential-safe sha256 digest of a data payload."""

    def test_deterministic(self) -> None:
        """Hashing the same payload twice gives the same digest."""
        payload = {"year": 2026, "levels": [{"code": "A", "salary": "1000.00"}]}
        assert source_hash(payload) == source_hash(payload)

    def test_ignores_source_hash_key(self) -> None:
        """A nested source_hash key does not affect the digest."""
        bare = {"a": 1, "ruleset": {"id": "x"}}
        hashed = {"a": 1, "ruleset": {"id": "x", "source_hash": "0" * 64}}
        assert source_hash(bare) == source_hash(hashed)

    def test_status_field_is_covered(self) -> None:
        """Adding a field changes the digest."""
        bare = {"a": 1}
        modified = {"a": 1, "b": 2}
        assert source_hash(bare) != source_hash(modified)

    def test_sorted_keys_are_ordering_independent(self) -> None:
        """Key order does not affect the digest."""
        raw = {"b": 2, "a": 1}
        shuffled = {"a": 1, "b": 2}
        assert source_hash(raw) == source_hash(shuffled)

    def test_non_ascii_is_stable(self) -> None:
        """Non-ASCII characters are encoded as UTF-8 rather than JSON escapes."""
        expected = hashlib.sha256(b'{"nome":"citt\xc3\xa0"}').hexdigest()
        assert source_hash({"nome": "città"}) == expected

    def test_digest_shape(self) -> None:
        """Digest is a 64-char lowercase hex string."""
        digest = source_hash({"x": [1, 2, 3]})
        assert len(digest) == 64
        assert digest == digest.lower()


class TestRulesetIdentity:
    """RulesetIdentity metadata model."""

    def test_open_ended_effective_until(self) -> None:
        """effective_until may be None (open-ended ruleset)."""
        ident = _identity()
        assert ident.effective_until is None
        assert ident.effective_from == date(2025, 1, 1)
        assert ident.id == "ccnl/metalmeccanico-federmeccanica"

    def test_closed_effective_until(self) -> None:
        """effective_until is parsed to a date when present."""
        ident = _identity(effective_until="2027-12-31")
        assert ident.effective_until == date(2027, 12, 31)

    def test_str_is_id_at_version(self) -> None:
        """str() collapses the identity to 'id@version'."""
        ident = _identity()
        assert str(ident) == "ccnl/metalmeccanico-federmeccanica@2026.1"

    def test_extra_keys_rejected(self) -> None:
        """Unknown extra keys raise ValidationError (extra='forbid')."""
        with pytest.raises(ValidationError, match="extra_forbidden"):
            _identity(unexpected="surprise")

    def test_missing_required_key_raises(self) -> None:
        """Missing required fields raise ValidationError."""
        with pytest.raises(ValidationError):
            RulesetIdentity.model_validate({"id": "x"})

    def test_version_mutation_blocked(self) -> None:
        """RulesetIdentity.version must reject direct assignment (N02).

        Before frozen=True was added, mutating a cached RulesetIdentity silently
        falsified the audit trail for all subsequent computations sharing that
        object.
        """
        ident = _identity()
        with pytest.raises((TypeError, AttributeError, ValidationError)):
            ident.version = "probe"  # type: ignore[misc]

    def test_id_mutation_blocked(self) -> None:
        """RulesetIdentity.id must reject direct assignment (N02)."""
        ident = _identity()
        with pytest.raises((TypeError, AttributeError, ValidationError)):
            ident.id = "fake/id"  # type: ignore[misc]

    def test_model_dump_json_roundtrip(self) -> None:
        """RulesetIdentity serialises and restores correctly via JSON."""
        ident = _identity(effective_until="2027-12-31")
        payload = ident.model_dump_json()
        restored = RulesetIdentity.model_validate_json(payload)
        assert str(restored) == str(ident)
        assert restored.source_type is ident.source_type

    def test_source_type_coerced_to_enum(self) -> None:
        """source_type string is coerced to the SourceType member."""
        for st in SourceType:
            ident = _identity(source_type=st.value)
            assert ident.source_type is st

    def test_missing_source_type_raises(self) -> None:
        """source_type is required; omitting it raises ValidationError."""
        block: dict[str, object] = {
            "id": "ccnl/test",
            "version": "2026.1",
            "effective_from": "2025-01-01",
            "published_at": "2026-09-07",
            "source": "https://example.com",
            "source_hash": "0" * 64,
        }
        with pytest.raises(ValidationError):
            RulesetIdentity.model_validate(block)
