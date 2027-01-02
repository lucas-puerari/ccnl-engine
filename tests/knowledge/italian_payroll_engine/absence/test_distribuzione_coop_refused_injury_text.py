"""Distribuzione cooperativa 2011 (CNEL 92765), p. 92: an injury INAIL refuses.

Art. 166 c. 1: "L'integrazione a carico dell'impresa cooperativa di cui al 3º, 4º
e 5º comma dell'art. 164 è estesa anche ai lavoratori colpiti da infortunio".
Art. 164 c. 5: "Ferma restando la corresponsione della normale retribuzione per i
primi tre giorni [...], l'integrazione a carico della cooperativa non è dovuta per
i giorni in cui l'INPS non corrisponda, per qualsiasi motivo, l'indennità".

Level 4, injured on Monday 2 March 2026 and absent to the 31st.  The day of the
injury and the three waiting days keep their pay, 67.85 x 3 = 203.55; the other 22
days from Monday to Saturday lose 1,764.02 x 22 / 26 = 1,492.63.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.distribuzione_coop_cases import (
    amount,
    items,
    run,
)

pytestmark = pytest.mark.census("distribuzione-cooperativa-ancc")


def _injury(*, recognized: bool | None) -> WorkInjuryEvent:
    return WorkInjuryEvent(
        date(2026, 3, 2), date(2026, 3, 31), inail_recognized=recognized
    )


def test_a_refused_injury_keeps_the_waiting_days_alone() -> None:
    """1,492.63 is lost, and no top-up gives any of it back."""
    result = run(3, _injury(recognized=False))

    waiting = amount(result, "_crnz")
    assert waiting == Decimal("203.55")
    assert amount(result, "_abs") - waiting == Decimal("1492.63")
    assert not items(result, "_intg")
    # Of the 1,764.02 stay 271.39; the worker pays 9.75667% of 271 on them, 26.44,
    # and not of a month at the INPS daily minimum (1,511).
    assert amount(result, "inps_employee_2026-03-regular") == Decimal("26.44")
    assert result.period_net == Decimal("244.95")
    codes = {i.code: i.blocks for i in result.issues}
    assert codes["injury_refused_by_inail"] is False


@pytest.mark.parametrize("recognized", [None, True])
def test_a_recognised_or_unstated_injury_has_the_top_up(
    recognized: bool | None,
) -> None:
    """To the net of a worked month: 127.08 over what INAIL pays the worker."""
    result = run(3, _injury(recognized=recognized))

    assert amount(result, "_intg") == Decimal("127.08")
    assert "injury_refused_by_inail" not in {i.code for i in result.issues}
