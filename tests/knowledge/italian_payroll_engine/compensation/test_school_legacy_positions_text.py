"""The awarded pre-classification ATA positions and their replacement."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


@pytest.mark.parametrize(
    ("level", "code", "old_amount", "new_amount"),
    [
        ("COLLABORATORE_SCOLASTICO", "ATA_POSITION_COLLABORATOR", "46.15", "58.33"),
        ("ASSISTENTE", "ATA_POSITION_FIRST", "92.31", "108.33"),
        ("ASSISTENTE", "ATA_POSITION_SECOND", "138.46", "166.67"),
    ],
)
def test_legacy_position_and_may_switch(
    level: str, code: str, old_amount: str, new_amount: str
) -> None:
    """Sequenza 25.7.2008 art. 2 cc. 2-4 (SNALS text, unpaginated).

    600, 1,200 and 1,800 divided by 13; on 1 May 2024 700, 1,300 and
    2,000 divided by 12 (E1.9 p. 259, art. 59 c. 1 p. 78).
    """
    ccnl = load_ccnl("istruzione-ricerca-aran")
    grid = ccnl.level_by_code(level).fixed_allowances
    legacy = {a.code: a for a in grid}[code + "_LEGACY"]
    current = {a.code: a for a in grid}[code]
    april, may = date(2024, 4, 30), date(2024, 5, 1)
    assert legacy.monthly.value_at(april).quantize(Decimal("0.01")) == Decimal(
        old_amount
    )
    assert legacy.months_per_year == 13
    assert not current.monthly.applies_on(april)
    assert not legacy.monthly.applies_on(may)
    assert current.monthly.value_at(may).quantize(Decimal("0.01")) == Decimal(
        new_amount
    )
    assert current.months_per_year == 12
    if code == "ATA_POSITION_FIRST":
        assert legacy.excluded_roles == ("ata_position_second",)
