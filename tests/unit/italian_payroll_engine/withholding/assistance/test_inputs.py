"""Validation of the 730-4 statement inputs."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.withholding.assistance.inputs import (
    Form730Kind,
    Form730Line,
    Form730Settlement,
)

_LINE = Form730Line(Form730Kind.IRPEF_BALANCE, Decimal(1))


@pytest.mark.parametrize(
    ("model", "values", "field", "message"),
    [
        (
            Form730Line,
            {"kind": "unknown", "amount": Decimal(1)},
            "Form730Line.kind",
            None,
        ),
        (
            Form730Line,
            {"kind": Form730Kind.IRPEF_BALANCE, "amount": 1},
            "Form730Line.amount",
            None,
        ),
        (
            Form730Settlement,
            {"received_on": None, "lines": ()},
            "Form730Settlement.received_on",
            None,
        ),
        (
            Form730Settlement,
            {"received_on": date(2026, 6, 1), "lines": None},
            "Form730Settlement.lines",
            None,
        ),
        (
            Form730Settlement,
            {"received_on": date(2026, 6, 1), "lines": (1,)},
            "Form730Settlement.lines[0]",
            None,
        ),
        (
            Form730Settlement,
            {"received_on": date(2026, 6, 1), "lines": (_LINE, _LINE)},
            "Form730Settlement.lines",
            "Form730Settlement.lines must hold each kind once",
        ),
        (
            Form730Settlement,
            {"received_on": date(2026, 6, 1), "lines": (), "installments": 0},
            "Form730Settlement.installments",
            None,
        ),
    ],
)
def test_invalid_inputs_report_field_and_feature(
    model: type[Form730Line | Form730Settlement],
    values: dict[str, Any],
    field: str,
    message: str | None,
) -> None:
    """Rejected inputs identify the field and the fiscal adjustment feature."""
    with pytest.raises(InvalidInputError) as caught:
        model(**values)
    assert caught.value.field == field
    assert caught.value.feature == "fiscal_adjustment"
    if message is not None:
        assert str(caught.value) == message
