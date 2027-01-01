"""The work province: an ISO 3166-2:IT province code, apart from the residence."""

from __future__ import annotations

from functools import partial
from typing import cast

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
    ("code", "field", "feature", "message"),
    [
        *[
            (code, "PeriodFacts.work_province", "territorial", r"^work_province must")
            for code in ("RG", "IT-rg", "IT-45", "IT-RGX", "it-RG", " IT-RG", "")
        ],
        (
            "RG",
            "PeriodFacts.travel.host_province",
            "travel",
            r"^host_province must be an ISO 3166-2:IT province code",
        ),
        (
            12,
            "PeriodFacts.travel.host_province",
            "travel",
            r"^PeriodFacts\.travel\.host_province must be a str",
        ),
    ],
)
def test_rejected_codes_report_the_field_and_owning_feature(
    code: str | int, field: str, feature: str, message: str
) -> None:
    """Both malformed strings and wrong types keep the caller's error context.

    A region code, a lower-case sigla or a bare sigla is not a province.
    """
    validate = (
        partial(PeriodFacts, work_province=cast("str", code))
        if field == "PeriodFacts.work_province"
        else partial(check_province_code, cast("str", code), field, feature)
    )
    with pytest.raises(InvalidInputError, match=message) as info:
        validate()
    assert info.value.field == field
    assert info.value.feature == feature


def test_a_non_string_code_raises() -> None:
    """The code is a string."""
    with pytest.raises(InvalidInputError, match="work_province"):
        check_province_code(12)  # type: ignore[arg-type]
