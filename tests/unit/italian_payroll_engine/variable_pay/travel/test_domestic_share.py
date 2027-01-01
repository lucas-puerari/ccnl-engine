"""Lavoro domestico art. 33 c. 2: 20% of the daily minimum of Tabella A.

The minimum of the levels D and D super comprises the function allowance of
207.69 (art. 34 c. 2 a): (1404.51 + 207.69) x 20% / 26 = 12.40.
"""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.working_time.travel.share.models import TravelDailyShare


def test_only_the_minimum_names_what_it_includes() -> None:
    """The wider bases already hold every allowance."""
    fields = {"rate": Decimal("0.2"), "divisor": Decimal(26)}
    included = ("INDENNITA_FUNZIONE",)

    TravelDailyShare.model_validate({**fields, "base": "minimum", "included": included})
    with pytest.raises(ValidationError, match="only a share of the minimo"):
        TravelDailyShare.model_validate({
            **fields,
            "base": "pay",
            "included": included,
        })
