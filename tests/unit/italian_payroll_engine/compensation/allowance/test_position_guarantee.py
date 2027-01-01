"""Area Sanità art. 17 CCNL 27.2.2026: the guaranteed minimum of the posizione.

Over 20 years as dirigente the posizione complessiva is at least 9.100 a year
over 13, 700,00 a month; the parte fissa of the incarico professionale is
6.798 a year, 522,92 a month, so the top-up is 177,08 less the parte
variabile (IndividualElement ``posizione_variabile``); none for a
non-exclusive rapporto or a non-positive evaluation.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.compensation.allowance.models import Allowance


def test_absorbing_codes_need_the_absorption() -> None:
    """A narrowed absorption without ``absorbed_by_individual_excess`` is rejected."""
    with pytest.raises(ValueError, match="needs absorption"):
        Allowance.model_validate({
            "code": "X",
            "description": "x",
            "monthly": {
                "periods": [
                    {"valid_from": "2026-01-01", "valid_until": None, "value": "1"}
                ]
            },
            "absorbing_codes": ["posizione_variabile"],
        })
