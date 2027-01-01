"""The work province: an ISO 3166-2:IT province code, apart from the residence."""

from __future__ import annotations

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.facts.inputs import PeriodFacts
from italian_payroll_engine.territorial.province.validators import check_province_code


@pytest.mark.parametrize("code", [None, "IT-RG", "IT-MI", "IT-BZ"])
def test_a_province_code_or_none_is_accepted(code: str | None) -> None:
    """``None`` is unknown; a code is ``IT-`` and the two-letter sigla."""
    check_province_code(code)
    assert PeriodFacts(work_province=code).work_province == code


@pytest.mark.parametrize(
    "code", ["RG", "IT-rg", "IT-45", "IT-RGX", "it-RG", " IT-RG", ""]
)
def test_a_malformed_code_raises(code: str) -> None:
    """A region code, a lower-case sigla or a bare sigla is not a province."""
    with pytest.raises(InvalidInputError, match="work_province") as info:
        PeriodFacts(work_province=code)
    assert info.value.field == "PeriodFacts.work_province"


def test_a_non_string_code_raises() -> None:
    """The code is a string."""
    with pytest.raises(InvalidInputError, match="work_province"):
        check_province_code(12)  # type: ignore[arg-type]
