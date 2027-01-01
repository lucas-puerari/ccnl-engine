"""Chimica: the elemento perequativo of an employer without a premio.

Renewal of 15/10/2015, p. 9: the firms "nelle quali non è contrattato il
premio di partecipazione" apply the premio variabile PMI or, "in qualità di
elemento perequativo", the table of p. 22: from 1/1/2018 D 31, A 41.
An employer that does not state whether it has a premio pays it, with a
notice that does not block the run (general criterion 4).
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.compensation.allowance.models import Allowance


def test_paid_when_unstated_needs_what_replaces_it() -> None:
    """The flag reads the employer fact of ``replaced_by``: without it, refused."""
    monthly = {
        "periods": [{"valid_from": "2018-01-01", "valid_until": None, "value": "21"}]
    }
    base = {"code": "X", "description": "x", "monthly": monthly}
    with pytest.raises(ValidationError, match="paid_when_unstated needs replaced_by"):
        Allowance.model_validate(base | {"paid_when_unstated": True})
    kept = Allowance.model_validate(
        base | {"paid_when_unstated": True, "replaced_by": "second_level_premium"}
    )
    assert kept.paid_when_unstated
