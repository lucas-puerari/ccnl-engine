"""Tests for the italian-payroll-engine structured error hierarchy."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.errors import (
    PUBLIC_ERROR_CODES,
    DataIntegrityError,
    InvalidInputError,
    MissingRuleError,
    OutOfScopeError,
    PayrollEngineError,
    UnknownCcnlError,
    UnknownLevelError,
    UnsupportedTaxYearError,
)


class TestPayrollEngineError:
    """PayrollEngineError is the base exception class."""

    def test_is_exception(self) -> None:
        """PayrollEngineError subclasses Exception."""
        assert issubclass(PayrollEngineError, Exception)

    def test_structured_fields(self) -> None:
        """All structured fields are stored as attributes."""
        err = PayrollEngineError(
            "test",
            code="test_code",
            feature="payroll",
            ruleset="metalmeccanico",
            remediation="fix it",
            result_usable=True,
        )
        assert err.code == "test_code"
        assert err.feature == "payroll"
        assert err.ruleset == "metalmeccanico"
        assert err.remediation == "fix it"
        assert err.result_usable is True

    def test_defaults_to_non_usable_result(self) -> None:
        """result_usable defaults to False."""
        err = PayrollEngineError("test", code="x")
        assert err.result_usable is False
        assert err.feature is None
        assert err.ruleset is None
        assert err.remediation is None


class TestUnknownCcnlError:
    """UnknownCcnlError reports an unresolvable CCNL identifier."""

    def test_is_italian_payroll_engine_error(self) -> None:
        """UnknownCcnlError is a PayrollEngineError."""
        assert issubclass(UnknownCcnlError, PayrollEngineError)

    def test_no_suggestions(self) -> None:
        """Message omits the Did-you-mean clause when no suggestions given."""
        err = UnknownCcnlError("bad-id")
        assert err.suggestions == ()
        assert "bad-id" in str(err)
        assert "Did you mean" not in str(err)
        assert err.code == "unknown_ccnl"
        assert err.ccnl_id == "bad-id"
        assert err.remediation == (
            "Call engine.list_contracts() for the valid CCNL identifiers."
        )

    def test_with_suggestions(self) -> None:
        """Message includes suggestions when provided."""
        err = UnknownCcnlError("metal", ("metalmeccanico", "metallurgico"))
        assert "Did you mean" in str(err)
        assert "metalmeccanico" in str(err)

    def test_suggestions_capped_at_three(self) -> None:
        """Message shows at most three suggestions regardless of tuple length."""
        suggestions = ("a", "b", "c", "d", "e")
        err = UnknownCcnlError("x", suggestions)
        assert err.suggestions == suggestions
        msg = str(err)
        assert "'d'" not in msg
        assert "'e'" not in msg


class TestUnknownLevelError:
    """UnknownLevelError reports a missing level code within a CCNL."""

    def test_is_italian_payroll_engine_error(self) -> None:
        """UnknownLevelError is a PayrollEngineError."""
        assert issubclass(UnknownLevelError, PayrollEngineError)

    def test_message(self) -> None:
        """Both level_code and ccnl_id appear in the error message."""
        err = UnknownLevelError("Q1", "metalmeccanico-federmeccanica")
        assert "Q1" in str(err)
        assert "metalmeccanico-federmeccanica" in str(err)
        assert err.code == "unknown_level"
        assert err.ruleset == "metalmeccanico-federmeccanica"
        assert err.level_code == "Q1"
        assert err.ccnl_id == "metalmeccanico-federmeccanica"
        assert err.remediation == (
            "Check the level codes available in CCNL 'metalmeccanico-federmeccanica' "
            "via the CCNL data bundle."
        )


class TestOutOfScopeError:
    """OutOfScopeError signals that a computation is outside CCNL scope."""

    def test_is_italian_payroll_engine_error(self) -> None:
        """OutOfScopeError is a PayrollEngineError."""
        assert issubclass(OutOfScopeError, PayrollEngineError)

    def test_is_not_value_error(self) -> None:
        """OutOfScopeError does not subclass ValueError."""
        assert not issubclass(OutOfScopeError, ValueError)

    def test_stores_reason_and_feature(self) -> None:
        """reason, feature, ruleset are stored; code is always 'out_of_scope'."""
        err = OutOfScopeError(
            "no track found",
            reason="no_track",
            feature="apprenticeship",
            ruleset="metalmeccanico",
        )
        assert err.code == "out_of_scope"
        assert err.reason == "no_track"
        assert err.feature == "apprenticeship"
        assert err.ruleset == "metalmeccanico"
        assert err.result_usable is False

    def test_no_reason_defaults_to_none(self) -> None:
        """Reason defaults to None when not supplied."""
        err = OutOfScopeError("out of scope")
        assert err.code == "out_of_scope"
        assert err.reason is None

    def test_no_track_reason(self) -> None:
        """reason='no_track' is storable and retrievable.

        Raises:
            OutOfScopeError: always (this is the point of the test).
        """
        msg = "no track"
        with pytest.raises(OutOfScopeError) as exc_info:
            raise OutOfScopeError(msg, reason="no_track", feature="apprenticeship")
        assert exc_info.value.reason == "no_track"
        assert exc_info.value.code == "out_of_scope"

    def test_ambiguous_track_reason(self) -> None:
        """reason='ambiguous_track' is storable.

        Raises:
            OutOfScopeError: always (this is the point of the test).
        """
        msg = "ambiguous"
        with pytest.raises(OutOfScopeError) as exc_info:
            raise OutOfScopeError(
                msg, reason="ambiguous_track", feature="apprenticeship"
            )
        assert exc_info.value.reason == "ambiguous_track"

    def test_no_period_reason(self) -> None:
        """reason='no_period' is storable.

        Raises:
            OutOfScopeError: always (this is the point of the test).
        """
        msg = "no period"
        with pytest.raises(OutOfScopeError) as exc_info:
            raise OutOfScopeError(msg, reason="no_period", feature="apprenticeship")
        assert exc_info.value.reason == "no_period"


class TestDataIntegrityError:
    """DataIntegrityError signals corrupted or inconsistent knowledge-base data."""

    def test_is_italian_payroll_engine_error(self) -> None:
        """DataIntegrityError is a PayrollEngineError."""
        assert issubclass(DataIntegrityError, PayrollEngineError)

    def test_is_not_value_error(self) -> None:
        """DataIntegrityError does not subclass ValueError."""
        assert not issubclass(DataIntegrityError, ValueError)

    def test_code_is_data_integrity(self) -> None:
        """Code is always 'data_integrity'."""
        err = DataIntegrityError("hash mismatch")
        assert err.code == "data_integrity"

    def test_can_raise(self) -> None:
        """DataIntegrityError can be raised and caught as PayrollEngineError.

        Raises:
            DataIntegrityError: always (this is the point of the test).
        """
        msg = "mismatch"
        with pytest.raises(PayrollEngineError):
            raise DataIntegrityError(msg)

    def test_stores_remediation(self) -> None:
        """Remediation attribute is stored when provided."""
        err = DataIntegrityError("mismatch", remediation="rerun rehash script")
        assert err.remediation == "rerun rehash script"


class TestInvalidInputError:
    """InvalidInputError signals invalid caller-supplied inputs."""

    def test_is_italian_payroll_engine_error(self) -> None:
        """InvalidInputError is a PayrollEngineError."""
        assert issubclass(InvalidInputError, PayrollEngineError)

    def test_is_not_a_value_error(self) -> None:
        """Like every public error it is caught as PayrollEngineError only."""
        assert not issubclass(InvalidInputError, ValueError)

    def test_code_is_invalid_input(self) -> None:
        """Code is always 'invalid_input'."""
        err = InvalidInputError("bad date range")
        assert err.code == "invalid_input"

    def test_stores_the_field(self) -> None:
        """The path of the rejected field is stored, ``None`` by default."""
        err = InvalidInputError("bad", field="PeriodFacts.events[0]")
        assert err.field == "PeriodFacts.events[0]"
        assert InvalidInputError("bad").field is None

    def test_stores_feature_and_remediation(self) -> None:
        """Feature and remediation are stored when provided."""
        err = InvalidInputError("bad", feature="payroll", remediation="check inputs")
        assert err.feature == "payroll"
        assert err.remediation == "check inputs"


class TestUnsupportedTaxYearError:
    """UnsupportedTaxYearError names the tax year the bundle lacks."""

    def test_year_only(self) -> None:
        """Without a sector the message names the whole year."""
        err = UnsupportedTaxYearError(2027)
        assert isinstance(err, PayrollEngineError)
        assert err.code == "unsupported_tax_year"
        assert err.year == 2027
        assert err.sector is None
        assert str(err) == "No tax tables for tax year 2027 in the knowledge bundle"

    @pytest.mark.parametrize(
        ("supported", "years"),
        [((), "none"), ((2025, 2026), "2025, 2026")],
    )
    def test_remediation_lists_supported_years(
        self, supported: tuple[int, ...], years: str
    ) -> None:
        """The remediation lists every supported year, or none if unknown."""
        err = UnsupportedTaxYearError(2027, supported=supported)
        assert err.remediation == (
            f"Supported tax years: {years} (catalog.supported_tax_years); "
            "upgrade the knowledge bundle once the year is published."
        )

    def test_with_sector(self) -> None:
        """A sector narrows the message to the missing table."""
        err = UnsupportedTaxYearError(2027, sector="terziario")
        assert err.sector == "terziario"
        assert "tax year 2027 for sector 'terziario'" in str(err)
        assert err.remediation is not None


class TestMissingRuleError:
    """MissingRuleError names the rule, the date and the declared gap."""

    def test_without_context(self) -> None:
        """Without a feature or ruleset the message names a rule."""
        err = MissingRuleError("the rule starts on 2026-07-01", as_of=date(2026, 6, 1))
        assert isinstance(err, PayrollEngineError)
        assert not isinstance(err, ValueError)
        assert err.code == "missing_rule"
        assert err.as_of == date(2026, 6, 1)
        assert err.gap_kind is None
        assert err.detail == "the rule starts on 2026-07-01"
        assert str(err) == "no rule value on 2026-06-01: the rule starts on 2026-07-01"

    def test_with_context(self) -> None:
        """The feature and ruleset are named in the message and stored."""
        err = MissingRuleError(
            "a gap",
            as_of=date(2026, 6, 1),
            gap_kind="missing",
            feature="seniority",
            ruleset="grafica-editoria-aieg",
            remediation="fix it",
        )
        assert str(err) == (
            "no seniority value of grafica-editoria-aieg on 2026-06-01: a gap"
        )
        assert (err.feature, err.ruleset, err.gap_kind, err.remediation) == (
            "seniority",
            "grafica-editoria-aieg",
            "missing",
            "fix it",
        )


class TestPublicErrorCodes:
    """PUBLIC_ERROR_CODES is a stable contract."""

    _EXPECTED: frozenset[str] = frozenset({
        "unknown_ccnl",
        "unknown_level",
        "out_of_scope",
        "data_integrity",
        "invalid_input",
        "missing_required_fact",
        "unsupported_tax_year",
        "missing_rule",
    })

    def test_exact_set(self) -> None:
        """PUBLIC_ERROR_CODES matches the declared expected set exactly."""
        assert PUBLIC_ERROR_CODES == self._EXPECTED

    def test_is_frozenset(self) -> None:
        """PUBLIC_ERROR_CODES is immutable."""
        assert isinstance(PUBLIC_ERROR_CODES, frozenset)

    def test_known_classes_use_public_codes(self) -> None:
        """All structured error classes use codes from PUBLIC_ERROR_CODES."""
        instances = [
            UnknownCcnlError("x"),
            UnknownLevelError("L1", "ccnl/x"),
            OutOfScopeError("x"),
            DataIntegrityError("x"),
            InvalidInputError("x"),
            UnsupportedTaxYearError(2027),
            MissingRuleError("x", as_of=date(2026, 6, 1)),
        ]
        for err in instances:
            assert err.code in PUBLIC_ERROR_CODES, (
                f"{type(err).__name__}.code={err.code!r} not in PUBLIC_ERROR_CODES"
            )


def test_at_most_three_suggestions_are_shown() -> None:
    """The first three, in the order given."""
    error = UnknownCcnlError("x", ("a", "b", "c", "d"))

    assert str(error) == "Unknown CCNL: 'x' Did you mean: 'a', 'b', 'c'?"
