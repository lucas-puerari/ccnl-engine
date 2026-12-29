"""Unit tests for the apprenticeship scaling of MonthlyPayChain."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.compensation.element.types import (
    ApprenticeshipScaling,
    MonthlyPayChain,
)
from italian_payroll_engine.compensation.models import Allowance

_D = Decimal


def _allowance(code: str, *, relevant: bool) -> Allowance:
    return Allowance(
        code=code,
        description=code,
        monthly=TimeSeries.model_validate({
            "periods": [
                {"valid_from": "2020-01-01", "valid_until": None, "value": "1.00"}
            ]
        }),
        apprenticeship_pct_relevant=relevant,
    )


_CONTINGENZA = _allowance("CONTINGENZA", relevant=True)
_EDR = _allowance("EDR", relevant=False)


def _chain(seniority: str = "0.00") -> MonthlyPayChain:
    return MonthlyPayChain(
        base=_D("1307.47"),
        seniority=_D(seniority),
        allowances=((_CONTINGENZA, _D("522.19")), (_EDR, _D("41.85"))),
    )


class TestScaledForApprenticeship:
    """Only the base and the relevant allowances are reduced."""

    def test_exempt_allowance_keeps_full_value(self) -> None:
        """75% of 1307.47 and 522.19, rounded half up; EDR stays 41.85.

        The seniority is the apprentice amount, already set for
        apprentices: it stays 20.00 instead of being reduced a second time.
        """
        result = _chain("20.00").scaled_for_apprenticeship(_D("0.75"))

        assert result.base == _D("980.60")
        assert result.seniority == _D("20.00")
        assert result.allowances == (
            (_CONTINGENZA, _D("391.64")),
            (_EDR, _D("41.85")),
        )

    def test_a_ccnl_can_scale_the_seniority_too(self) -> None:
        """Calzaturiero art. 23: 20.00 at 75% is 15.00."""
        result = _chain("20.00").scaled_for_apprenticeship(
            _D("0.75"), seniority_scaled=True
        )

        assert (result.base, result.seniority) == (_D("980.60"), _D("15.00"))
        assert result.allowances[1] == (_EDR, _D("41.85"))

    def test_extra_month_scaling_still_reduces_every_component(self) -> None:
        """``scaled`` is the extra-month rateo and ignores the flag."""
        result = _chain().scaled(_D("0.5"))

        assert result.allowances[1] == (_EDR, _D("20.93"))


class TestApprenticeshipScalingOf:
    """The scaling lists the components it reduced and those paid in full."""

    def test_lists_scaled_and_unscaled_components(self) -> None:
        """Seniority, listed when the chain carries some, is paid in full."""
        scaling = ApprenticeshipScaling.of(_chain("20.00"), _D("0.75"))

        assert scaling == ApprenticeshipScaling(
            percentage=_D("0.75"),
            scaled=("base_salary", "CONTINGENZA"),
            unscaled=("seniority", "EDR"),
        )

    def test_omits_seniority_when_none_is_due(self) -> None:
        """A chain without seniority scales the base and relevant allowances."""
        scaling = ApprenticeshipScaling.of(_chain(), _D("0.80"))

        assert scaling.scaled == ("base_salary", "CONTINGENZA")

    def test_lists_a_scaled_seniority_among_the_reduced(self) -> None:
        """With the seniority scaled it moves to the reduced components."""
        scaling = ApprenticeshipScaling.of(
            _chain("20.00"), _D("0.75"), seniority_scaled=True
        )

        assert scaling == ApprenticeshipScaling(
            percentage=_D("0.75"),
            scaled=("base_salary", "seniority", "CONTINGENZA"),
            unscaled=("EDR",),
        )

    def test_a_scaled_chain_without_seniority_lists_none(self) -> None:
        """No seniority due: nothing to list either way."""
        scaling = ApprenticeshipScaling.of(_chain(), _D("0.75"), seniority_scaled=True)

        assert (scaling.scaled, scaling.unscaled) == (
            ("base_salary", "CONTINGENZA"),
            ("EDR",),
        )


def test_an_allowance_apprentices_have_no_right_to() -> None:
    """The chain of an apprentice drops it whole, that of the others keeps it."""
    reserved = _CONTINGENZA.model_copy(
        update={"code": "RESERVED", "apprentices": False}
    )
    chain = MonthlyPayChain(
        base=_D("1000.00"),
        seniority=_D("0.00"),
        allowances=((reserved, _D("33.00")), (_EDR, _D("41.85"))),
    )
    assert [a.code for a, _ in chain.for_apprentice(True).allowances] == ["EDR"]
    kept = [a.code for a, _ in chain.for_apprentice(False).allowances]
    assert kept == ["RESERVED", "EDR"]
