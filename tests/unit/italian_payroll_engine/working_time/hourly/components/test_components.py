"""Where the individual elements of the worker enter an hourly base."""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.hourly.components.rules import (
    counts_individual,
    ruled_individual,
)
from italian_payroll_engine.working_time.supplement.models import (
    HourlyBaseMethod,
    IndividualElementsRule,
    IndividualInBase,
)

_DEP = ("dep", Decimal("92.31"))
_RIA = ("ria", Decimal(100))
_ASSUMED = RuleProvenance(status=ProvenanceStatus.ASSUMED)
_GROSS = HourlyBaseMethod.GROSS_INCL_ALLOWANCES
_PAGA = HourlyBaseMethod.MINIMO_TABELLARE


@pytest.mark.parametrize("supplement", [False, True])
@pytest.mark.parametrize(
    "method", [HourlyBaseMethod.MINIMO_TABELLARE, HourlyBaseMethod.MINIMO_E_CONTINGENZA]
)
def test_a_band_on_the_paga_base_never_holds_them(
    method: HourlyBaseMethod, *, supplement: bool
) -> None:
    """The clause of the band names the paga base: the CCNL rule gives way."""
    assert not counts_individual(IndividualInBase.INCLUDED, method, supplement)


@pytest.mark.parametrize(
    ("where", "supplement", "held"),
    [
        (IndividualInBase.INCLUDED, False, True),
        (IndividualInBase.INCLUDED, True, True),
        (IndividualInBase.HOUR_ONLY, False, True),
        (IndividualInBase.HOUR_ONLY, True, False),
        (IndividualInBase.EXCLUDED, False, False),
        (IndividualInBase.EXCLUDED, True, False),
    ],
)
def test_the_rule_of_the_ccnl_decides_elsewhere(
    where: IndividualInBase, *, supplement: bool, held: bool
) -> None:
    """A band with no method of its own follows the CCNL."""
    assert counts_individual(where, None, supplement) is held


@pytest.mark.parametrize(
    ("where", "codes", "method", "supplement", "held"),
    [
        (IndividualInBase.INCLUDED, ("dep",), None, False, (_DEP,)),
        (IndividualInBase.INCLUDED, ("dep",), None, True, (_DEP,)),
        (IndividualInBase.INCLUDED, ("dep",), _GROSS, False, (_DEP, _RIA)),
        (IndividualInBase.INCLUDED, ("dep",), _PAGA, False, ()),
        (IndividualInBase.INCLUDED, ("other",), None, False, ()),
        (IndividualInBase.INCLUDED, None, None, False, (_DEP, _RIA)),
        (IndividualInBase.HOUR_ONLY, ("dep",), None, False, (_DEP,)),
        (IndividualInBase.HOUR_ONLY, ("dep",), None, True, ()),
        (IndividualInBase.EXCLUDED, None, None, False, ()),
    ],
)
def test_the_codes_narrow_the_base_of_the_ccnl_alone(
    where: IndividualInBase,
    codes: tuple[str, ...] | None,
    method: HourlyBaseMethod | None,
    *,
    supplement: bool,
    held: tuple[tuple[str, Decimal], ...],
) -> None:
    """A base with elements of its own holds the RIA the list leaves out."""
    rule = IndividualElementsRule(
        in_hourly_base=where, codes=codes, provenance=_ASSUMED
    )

    found = ruled_individual((_DEP, _RIA), rule, method, supplement=supplement)

    assert found == (held, "included" if held else "not_included")


@pytest.mark.parametrize(
    ("where", "codes"),
    [(IndividualInBase.EXCLUDED, ("dep",)), (IndividualInBase.INCLUDED, ())],
)
def test_codes_without_elements_in_the_base_are_refused(
    where: IndividualInBase, codes: tuple[str, ...]
) -> None:
    """A list in a base without elements, and an empty one, say nothing."""
    with pytest.raises(ValidationError):
        IndividualElementsRule(in_hourly_base=where, codes=codes, provenance=_ASSUMED)
