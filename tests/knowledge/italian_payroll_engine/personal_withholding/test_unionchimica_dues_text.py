"""Chimica affini PMI, art. 72 (text of 2009, PDF p. 276): the union dues.

"La delega dovrà contenere l'indicazione precisa dell'ammontare in percentuale sul
minimo tabellare [...] Le trattenute ed i relativi versamenti dovranno essere
effettuati mensilmente".  A delegation of 1% at level D: 22.67 a month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(_run, ccnl="chimica-affini-pmi-unionchimica", level="D")
_SEPTEMBER = date(2026, 9, 1)


def test_the_share_the_delegation_states() -> None:
    """Off the net of the twelve months, not of the tredicesima."""
    dues = Decimal("22.67")
    plain, month = run(9), run(9, dues_from=_SEPTEMBER, dues=dues)
    extra = run(12, thirteenth=True)
    delegated = run(12, thirteenth=True, dues_from=_SEPTEMBER, dues=dues)

    assert month.period_gross == plain.period_gross
    assert month.period_net == plain.period_net - dues
    assert delegated.period_net == extra.period_net


def test_the_amount_is_asked() -> None:
    """The contract sets no share."""
    result = run(9, dues_from=_SEPTEMBER)
    (asked,) = (i for i in result.issues if i.code == "union_dues_amount_unknown")

    assert (asked.fact, asked.blocks) == ("union_dues_amount", True)
