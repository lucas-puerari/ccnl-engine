"""Area Sanità: the posizione of the incarico and the esclusività by roles and years.

Art. 14 CCNL 27.2.2026: the parte fissa of the incarico professionale is
6.798 a year over 13, 65% for a non-exclusive rapporto; art. 64 CCNL
23.1.2024: the esclusività is 3.199,37 up to 5 years as dirigente, 12.913,35
from 5 to 15, 17.599,13 over 15, 23.461,08 for a direttore di struttura
complessa; none for a non-exclusive rapporto.
"""

from __future__ import annotations

from italian_payroll_engine.compensation.allowance.models import Allowance


def test_held_by_reads_every_role() -> None:
    """``role`` and ``also_roles`` are all needed; one excluded role is enough."""
    allowance = Allowance.model_validate({
        "code": "X",
        "description": "x",
        "monthly": {
            "periods": [{"valid_from": "2026-01-01", "valid_until": None, "value": "1"}]
        },
        "role": "a",
        "also_roles": ["b"],
        "excluded_roles": ["c"],
    })
    assert allowance.role_gated
    assert allowance.held_by(frozenset({"a", "b"}))
    assert not allowance.held_by(frozenset({"a"}))
    assert not allowance.held_by(frozenset({"a", "b", "c"}))
