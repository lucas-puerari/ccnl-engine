"""Facts of a garnishment or salary assignment and what the state carries."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.balance.obligation.models import EmploymentObligations
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.personal_withholding.damage.inputs import DamageClaim
from italian_payroll_engine.personal_withholding.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
    check_personal_withholdings,
)
from italian_payroll_engine.personal_withholding.models import WithheldToDate

_FIELDS: dict[str, Any] = {
    "withholding_id": "cessione_1",
    "kind": "salary_assignment",
    "notified_on": date(2026, 1, 10),
    "starts_on": date(2026, 2, 1),
    "total_due": Decimal(3000),
    "installment": Decimal(250),
}


def test_the_kind_is_read_from_its_value() -> None:
    """A string kind is normalized to the enum."""
    assert (
        PersonalWithholding(**_FIELDS).kind is PersonalWithholdingKind.SALARY_ASSIGNMENT
    )


@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"installment": None}, "installment"),
        ({"starts_on": date(2026, 1, 9)}, "starts_on"),
        ({"total_due": Decimal(0)}, "total_due"),
        ({"withholding_id": " "}, "withholding_id"),
        ({"kind": "unknown"}, "kind"),
        ({"notified_on": "2026-01-10"}, "notified_on"),
        ({"starts_on": "2026-02-01"}, "starts_on"),
        ({"installment": Decimal(0)}, "installment"),
        ({"installment": Decimal(-1)}, "installment"),
        ({"whole_at_end": "yes"}, "whole_at_end"),
        ({"whole_at_end": True}, "whole_at_end"),
        ({"damage": "invalid"}, "damage"),
        ({"damage": DamageClaim()}, "damage"),
    ],
)
def test_rejects_an_inconsistent_fact(change: dict[str, Any], field: str) -> None:
    """The installment is stated only where the law does not set the amount."""
    with pytest.raises(InvalidInputError, match=field) as exc:
        PersonalWithholding(**(_FIELDS | change))
    assert exc.value.field == f"PersonalWithholding.{field}"
    assert exc.value.feature == "personal_withholdings"


def test_two_withholdings_share_no_id() -> None:
    """An id names one order, in the request and in the state."""
    one = PersonalWithholding(**_FIELDS)
    with pytest.raises(InvalidInputError, match="share an id") as exc:
        check_personal_withholdings([one, one], "Employment.personal_withholdings")
    assert exc.value.field == "Employment.personal_withholdings"
    assert exc.value.feature == "personal_withholdings"
    for value, field in [
        (one, "Employment.personal_withholdings"),
        ([one, 42], "Employment.personal_withholdings[1]"),
    ]:
        with pytest.raises(InvalidInputError) as exc:
            check_personal_withholdings(value, "Employment.personal_withholdings")
        assert exc.value.field == field
        assert exc.value.feature == "personal_withholdings"
    carried = WithheldToDate("cessione_1", Decimal(250))
    with pytest.raises(ValueError, match="personal_withholdings"):
        EmploymentObligations(personal_withholdings=(carried, carried))
