"""Art. 188 c. 1, 2010 scan p. 159 (scan, OCR corrected).

"Il datore di lavoro, in luogo del preavviso, potrà dare al personale
licenziato, per l'intero periodo di preavviso stesso, la normale
retribuzione". Art. 187 p. 158: "4 e 5 20 giorni" (up to five years).
Dismissal 27 November 2026 without notice, level 4, hired 2025-01-01:
20 / 30 * (1,695.69 + 2 * 1,695.69 / 12) = EUR 1,318.87.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import run


@pytest.mark.census("turismo-federalberghi")
def test_dismissal_without_twenty_days_notice_pays_normal_remuneration() -> None:
    """The unworked twenty-day notice is indemnified at normal remuneration."""
    result = run(
        "regular",
        11,
        ended=date(2026, 11, 27),
        events=(NoticeIndemnityEvent(date(2026, 11, 27)),),
    )
    (item,) = [i for i in result.pay_items if i.item_id.endswith("_evt0")]

    assert item.amount == Decimal("1318.87")
