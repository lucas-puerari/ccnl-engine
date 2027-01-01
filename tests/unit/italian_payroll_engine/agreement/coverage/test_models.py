"""Temporal coverage of the rule series a run reads with each level."""

from __future__ import annotations

from datetime import date
from typing import Any

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.coverage.models import (
    CCNLCoverage,
    CoverageNote,
)
from italian_payroll_engine.agreement.coverage.rules import required_series
from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.agreement.types import NoteKind
from italian_payroll_engine.limitation.models import (
    LimitationStatus,
    MonetaryImpact,
    NoteLimitation,
)
from italian_payroll_engine.limitation.search.models import SearchedDocument
from tests.unit.italian_payroll_engine.builders import TEST_PROV, make_ccnl_dict

_LATE = "2021-01-01"


def _late(value: str = "5.00") -> dict[str, Any]:
    """Return a series starting a year after the pay tables of the fixture.

    Returns:
        A one-period series from 2021-01-01.
    """
    return {"periods": [{"valid_from": _LATE, "valid_until": None, "value": value}]}


def _declared(kind: str = "missing") -> dict[str, Any]:
    """Return the late series with the year before declared as a gap.

    Returns:
        A gap from 2020-01-01 to 2021-01-01, then a value.
    """
    gap = {"valid_from": "2020-01-01", "valid_until": _LATE, "gap_kind": kind}
    return {"periods": [gap, *_late()["periods"]]}


def _allowance(monthly: dict[str, Any]) -> dict[str, Any]:
    return {
        "code": "EDR",
        "description": "EDR",
        "monthly": monthly,
        "provenance": TEST_PROV,
    }


def _ccnl_with(**increments: Any) -> dict[str, Any]:  # noqa: ANN401
    data = make_ccnl_dict()
    data["parameters"]["seniority_increments"].update(increments)
    return data


class TestRejectsALateSeries:
    """A series a run reads must not start after its pay table."""

    def test_allowance(self) -> None:
        """An allowance starting after the base salary of its level."""
        data = make_ccnl_dict()
        data["levels"][0]["fixed_allowances"] = [_allowance(_late())]
        with pytest.raises(ValidationError, match=r"fixed_allowances\[EDR\]"):
            CCNL.model_validate(data)

    def test_level_amount(self) -> None:
        """A seniority amount starting after the base salary of its level."""
        data = _ccnl_with(amount_by_level={"4": _late()})
        with pytest.raises(ValidationError, match=r"amount_by_level\[4\]"):
            CCNL.model_validate(data)

    def test_category_amount(self) -> None:
        """A category seniority amount starting after the pay table."""
        data = _ccnl_with(amount_by_level_by_category={"operaio": {"3": _late()}})
        with pytest.raises(ValidationError, match=r"\[operaio\]\[3\]"):
            CCNL.model_validate(data)

    def test_tier_amount(self) -> None:
        """A tier amount starting after the pay table."""
        tier = {
            "cadence_months": 24,
            "maximum_count": 2,
            "amount_by_level": {"4": _late()},
            "provenance": TEST_PROV,
        }
        data = _ccnl_with(amount_by_level={}, maximum_count=2, tiers=[tier])
        with pytest.raises(ValidationError, match=r"tiers\[0\]\.amount_by_level\[4\]"):
            CCNL.model_validate(data)

    def test_apprentice_amount(self) -> None:
        """The apprentice amount must cover the first pay table of the CCNL."""
        data = _ccnl_with(apprentice_amount=_late())
        with pytest.raises(ValidationError, match="apprentice_amount starts on"):
            CCNL.model_validate(data)


class TestAcceptsADeclaredGap:
    """The range before a late value is declared with a gap period."""

    @pytest.mark.parametrize("kind", ["missing", "not_applicable", "unknown"])
    def test_gap_kinds(self, kind: str) -> None:
        """Every gap kind declares the range before the value."""
        data = make_ccnl_dict()
        data["levels"][0]["fixed_allowances"] = [_allowance(_declared(kind))]
        CCNL.model_validate(data)


class TestRequiredSeries:
    """The series a run reads and the date each must cover from."""

    def test_paths_and_starts(self) -> None:
        """CCNL-wide series cover the first pay table, a level's its own."""
        data = _ccnl_with(apprentice_amount=_declared())
        data["levels"][2]["base_salary"]["periods"][0]["valid_from"] = "2020-06-01"
        ccnl = CCNL.model_validate(data)
        found = {
            path: start
            for path, start, _ in required_series(ccnl.levels, ccnl.parameters)
        }
        assert found == {
            "parameters.additional_months": date(2020, 1, 1),
            "parameters.seniority_increments.apprentice_amount": date(2020, 1, 1),
            "parameters.seniority_increments.amount_by_level[4]": date(2020, 6, 1),
        }

    def test_level_without_a_salary_value_is_skipped(self) -> None:
        """A level whose base salary is all gap reads no other series."""
        data = make_ccnl_dict()
        for level in data["levels"]:
            level["base_salary"] = {
                "periods": [
                    {
                        "valid_from": "2020-01-01",
                        "valid_until": None,
                        "gap_kind": "unknown",
                    }
                ]
            }
        ccnl = CCNL.model_validate(data)
        assert list(required_series(ccnl.levels, ccnl.parameters)) == []
        assert list(required_series(ccnl.levels[:1], ccnl.parameters)) == []
        mixed = (*ccnl.levels[:2], CCNL.model_validate(make_ccnl_dict()).levels[2])
        paths = [path for path, _, _ in required_series(mixed, ccnl.parameters)]
        assert "parameters.seniority_increments.amount_by_level[4]" in paths


_LIMIT = NoteLimitation(variant="a_variant", remediation="read the clause")


def _note(**fields: object) -> CoverageNote:
    return CoverageNote.model_validate({"text": "what differs", **fields})


def _refusal(**fields: object) -> str:
    with pytest.raises(ValidationError) as caught:
        _note(**fields)
    (error,) = caught.value.errors()
    assert error["type"] == "value_error"
    return error["msg"]


def _simplification(**changes: object) -> dict[str, object]:
    fields: dict[str, object] = {
        "kind": NoteKind.SIMPLIFICATION,
        "capability": "sickness",
        "monetary_impact": MonetaryImpact.YES,
        "limitation": _LIMIT,
    }
    return {**fields, **changes}


def test_a_missing_note_names_the_capability_it_limits() -> None:
    """Without it the gap lowers no coverage."""
    assert "name the capability" in _refusal(kind=NoteKind.MISSING)
    assert _note(kind=NoteKind.MISSING, capability="sickness").capability == "sickness"


@pytest.mark.parametrize(
    "fields",
    [
        {"kind": NoteKind.SIMPLIFICATION},
        {
            "kind": NoteKind.MISSING,
            "capability": "sickness",
            "monetary_impact": MonetaryImpact.NO,
        },
    ],
)
def test_only_a_simplification_states_a_monetary_impact(
    fields: dict[str, object],
) -> None:
    """A simplification without one, another kind with one."""
    assert "state a monetary_impact" in _refusal(**fields)


def test_only_a_simplification_declares_a_limitation() -> None:
    """A missing rule is not a simplification of one."""
    message = _refusal(kind=NoteKind.MISSING, capability="sickness", limitation=_LIMIT)

    assert "only a 'simplification' note" in message


@pytest.mark.parametrize("impact", [MonetaryImpact.YES, MonetaryImpact.UNKNOWN])
@pytest.mark.parametrize("left_out", ["capability", "limitation"])
def test_a_simplification_that_can_move_an_amount_is_typed(
    impact: MonetaryImpact, left_out: str
) -> None:
    """It names its capability and declares its limitation."""
    fields = _simplification(monetary_impact=impact)

    assert _note(**fields).monetary_impact is impact
    del fields[left_out]
    assert "monetary impact" in _refusal(**fields)


def test_a_simplification_without_impact_may_stay_free_text() -> None:
    """No amount moves, so nothing has to be declared."""
    note = _note(kind=NoteKind.SIMPLIFICATION, monetary_impact=MonetaryImpact.NO)

    assert (note.capability, note.limitation) == (None, None)


def test_model_limitation_preserves_covered_paths() -> None:
    """Covered paths are anchored to the agreement file."""
    note = _note(
        **_simplification(
            limitation=NoteLimitation(
                variant="a_variant",
                remediation="read the clause",
                covers=("parameters.leave",),
                status=LimitationStatus.UNSOURCED,
                searched=(
                    SearchedDocument(
                        url="https://example.org/rules.pdf",
                        sha256="a" * 64,
                        title="Rules",
                    ),
                ),
            )
        )
    )
    limitation = note.model_limitation("example", "source")
    assert limitation is not None
    assert limitation.covers == ("agreement/example.json#parameters.leave",)


def test_model_limitation_without_a_declaration_is_none() -> None:
    """A non-monetary note can name a capability without a limitation."""
    note = _note(
        kind=NoteKind.SIMPLIFICATION,
        capability="sickness",
        monetary_impact=MonetaryImpact.NO,
    )
    assert note.model_limitation("example", "source") is None


def test_a_declared_limitation_names_its_capability() -> None:
    """Even when it moves no amount."""
    fields = _simplification(monetary_impact=MonetaryImpact.NO, capability=None)

    assert "must name its capability" in _refusal(**fields)


def test_a_limitation_variant_is_declared_once_in_a_file() -> None:
    """Its id is the CCNL and the variant, so a second one would collide."""
    first = _note(**_simplification())
    other = _note(
        **_simplification(
            limitation=NoteLimitation(variant="another", remediation="read")
        )
    )

    assert len(CCNLCoverage(notes=(first, other)).notes) == 2
    with pytest.raises(ValidationError, match="declared twice: \\['a_variant'\\]"):
        CCNLCoverage(notes=(first, first))
