"""The entry pay as a share of the minimo of the own level.

Logistica art. 11 ter (testo unico of 25 September 2025, p. 34), drivers
licensed for less than three years and hired a tempo indeterminato: "90%
della retribuzione tabellare" the first and the second year, 95% the third,
100% from the fourth.  At C3 the minimo of June 2026 is 1,971.61.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.models import UnderClassificationPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.models import EntryPay
from italian_payroll_engine.compensation.entry.rules import entry_level

_D = Decimal
_JUNE = date(2026, 6, 1)
_SHARES = EntryPay(
    periods=(
        UnderClassificationPeriod(
            months_from=0, months_until=24, levels_below=0, percentage=_D("0.90")
        ),
        UnderClassificationPeriod(
            months_from=24, months_until=36, levels_below=0, percentage=_D("0.95")
        ),
    )
)
_CCNL = load_ccnl("logistica-trasporto-confetra-viaggiante").model_copy(
    update={"entry_pay": _SHARES}
)


@pytest.mark.parametrize(
    ("hired", "minimo"),
    [
        (date(2026, 6, 1), "1774.45"),
        (date(2024, 7, 1), "1774.45"),
        (date(2024, 6, 1), "1873.03"),
        (date(2023, 7, 1), "1873.03"),
        (date(2023, 6, 1), "1971.61"),
    ],
)
def test_the_minimo_is_a_share_by_the_year_of_service(hired: date, minimo: str) -> None:
    """1,971.61 x 0.90 = 1,774.449; x 0.95 = 1,873.0295; whole after 36 months."""
    level = _CCNL.level_by_code("C3")
    paid = entry_level(_CCNL, level, True, hired, _JUNE)
    assert paid.base_salary.value_at(_JUNE) == _D(minimo)
    assert (paid.code, paid.fixed_allowances) == ("C3", level.fixed_allowances)


def test_a_driver_not_on_the_entry_pay_has_the_whole_minimo() -> None:
    """The firm did not choose it, or the licence is older."""
    level = _CCNL.level_by_code("C3")
    assert entry_level(_CCNL, level, False, _JUNE, _JUNE) is level


def test_a_share_of_a_lower_level() -> None:
    """Half the minimo of B3, one rank below: 1,970.37 / 2 = 985.185."""
    half = UnderClassificationPeriod(
        months_from=0, months_until=None, levels_below=1, percentage=_D("0.5")
    )
    ccnl = _CCNL.model_copy(update={"entry_pay": EntryPay(periods=(half,))})
    level = ccnl.level_by_code("C3")
    paid = entry_level(ccnl, level, True, _JUNE, _JUNE)
    assert paid.code == "B3"
    assert paid.base_salary.value_at(_JUNE) == _D("985.19")
