"""2014 art. 65 p. 64: wood family emergency paid working days.

'Al lavoratore che sia colpito da documentata grave infermita o lutto
per la perdita di un familiare entro il secondo grado ... verra concesso
un permesso straordinario retribuito di tre giorni lavorativi'. Stone
art. 66 on the same page additionally says 'tre giorni lavorativi all'anno'
and asks registry certification for a cohabitant. Neither clause defines a
daily divisor: the example /26 is declared, not an asserted contract rule.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_wood_three_paid_days_preserve_salary_not_unpaid_leave() -> None:
    """The art. 65 /26 illustration preserves EUR 189.20 at wood D."""
    agreement = load_ccnl("legno-lapidei-artigianato-confartigianato")
    wood_d = next(item for item in agreement.levels if item.code == "D")
    monthly = wood_d.base_salary.value_at(date(2026, 1, 1))
    assert monthly == Decimal("1639.71")
    daily = monthly / Decimal(26)
    assert (daily * 3).quantize(Decimal("0.01")) == Decimal("189.20")
    assert "Wood art. 65 gives THREE PAID WORKING DAYS" in (
        agreement.coverage.notes[24].text
    )
