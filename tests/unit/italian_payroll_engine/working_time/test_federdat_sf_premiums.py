"""FEDERDAT servizi fiduciari art. 143: the premiums on ordinary hours.

"lavoro domenicale/festivo: diurno 40% notturno 50% [...] indennità sesto
giorno: diurno/notturno 10%" (CCNL 9 luglio 2026, p. 72; art. 126 of the
2023 text is the same).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.models import model_window
from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.census("vigilanza-privata-federdat-sf")
def test_ordinary_sunday_and_holiday_premiums() -> None:
    """40% by day, 50% at night on Sunday and holiday hours, 10% the 6th day."""
    rules = load_ccnl("vigilanza-privata-federdat-sf").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    rates = {
        b.work.value: b.rate.value_at(date(2026, 7, 1))
        for b in rules.time_supplements.supplement_bands
    }

    assert rates == {
        "sunday": Decimal("0.40"),
        "holiday": Decimal("0.40"),
        "night_holiday": Decimal("0.50"),
        "night_sunday": Decimal("0.50"),
        "saturday_sixth_day": Decimal("0.10"),
    }


def test_the_tables_cover_the_window() -> None:
    """Level F ends with June 2026 by its level date, not by a table gap."""
    window = model_window(load_ccnl("vigilanza-privata-federdat-sf"))

    assert window is not None
    assert window.first_day == date(2023, 6, 1)
    assert window.last_day is None
