"""CNEL 2024 testo definitivo, Annex 4 (2018 agreement), §§8 and 13, pp. 74-75."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.rules import _apprentice_chain
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import OutOfScopeError

pytestmark = pytest.mark.census("scuole-private-agidae")


@pytest.mark.parametrize(
    ("level", "track", "tabellare"),
    [
        ("L1", None, Decimal("1686.20")),
        ("L4", "area_prima_ata_36", Decimal("1838.46")),
    ],
)
@pytest.mark.parametrize(("months", "percentage"), [(10, "0.90"), (12, "1.00")])
def test_eligible_ata_apprentice_pay(
    level: str, track: str | None, tabellare: Decimal, months: int, percentage: str
) -> None:
    """Verify tabular pay at months 11 and 13.

    L1: 1686.20 x .90 = 1517.58, x 1 = 1686.20.
    L4: 1838.46 x .90 = 1654.614 (rounded 1654.61), x 1 = 1838.46.
    """
    ccnl = load_ccnl("scuole-private-agidae")
    chain, rate, _ = _apprentice_chain(
        ccnl,
        ccnl.level_by_code(level),
        Apprentice(months_elapsed=months, track=track),
        0,
        frozenset(),
        date(2026, 9, 1),
    )
    assert isinstance(rate, Decimal)
    assert rate == Decimal(percentage)
    assert chain.base == tabellare
    assert (
        chain.scaled(rate).base
        == {
            ("L1", "0.90"): Decimal("1517.58"),
            ("L1", "1.00"): Decimal("1686.20"),
            ("L4", "0.90"): Decimal("1654.61"),
            ("L4", "1.00"): Decimal("1838.46"),
        }[level, percentage]
    )


@pytest.mark.parametrize("level", ["L4", "L6"])
def test_ineligible_post_or_level_is_refused(level: str) -> None:
    """An unnamed L4 post may teach; L6 is not an Annex 4 destination."""
    ccnl = load_ccnl("scuole-private-agidae")
    with pytest.raises(OutOfScopeError):
        _apprentice_chain(
            ccnl,
            ccnl.level_by_code(level),
            Apprentice(months_elapsed=10),
            0,
            frozenset(),
            date(2026, 9, 1),
        )
