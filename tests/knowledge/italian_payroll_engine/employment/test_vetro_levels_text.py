"""Vetro meccanizzato art. 11 (coordinated text of 2023, PDF p. 40): the qualifiche.

The table of the categories prints E "I-O" and E2, D and D2 "I-QS-O": an
impiegato, a qualifica speciale and an operaio share the pay of the position
and keep their own notice (art. 73) and sickness (art. 68).

Hired in January 2018, dismissed on 31 March 2026.  The month counts the
thirteenth: E (1,822.13 + 41.32 + 10.33) x 13 / 12 = 2,029.93, D (2,080.92 +
51.64 + 10.33) x 13 / 12 = 2,321.46.

- operaio of E: 16 working days, from 1 to 20 April: x 16 / 26 = 1,249.19;
- impiegato of E: a month and a half: x 1.5 = 3,044.89;
- qualifica speciale of D: a month and a half: x 1.5 = 3,482.20.

Sick from Monday 9 to Friday 20 March: the INPS pays the operaio only, 50%
of its base from the fourth day; an impiegato has the whole pay from the
employer.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import (
    dismissed,
    march_run,
    notice_paid,
)

pytestmark = pytest.mark.census("vetro-meccanizzato-assovetro")

_CCNL = "vetro-meccanizzato-assovetro"
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_QS = frozenset({"qualifica_speciale"})


@pytest.mark.parametrize(
    ("level", "category", "roles", "amount"),
    [
        ("E", _O, frozenset(), "1249.19"),
        ("E", _I, frozenset(), "3044.89"),
        ("D", _I, _QS, "3482.20"),
    ],
    ids=["operaio-of-E", "impiegato-of-E", "qualifica-speciale-of-D"],
)
def test_the_notice_of_each_qualifica(
    level: str, category: WorkerCategory, roles: frozenset[str], amount: str
) -> None:
    """The same position, the notice of the worker's own gruppo."""
    assert notice_paid(dismissed(_CCNL, level, category, roles)) == [Decimal(amount)]


@pytest.mark.parametrize("level", ["E", "E2", "D", "D2"])
def test_a_category_not_stated_is_asked_for(level: str) -> None:
    """No notice is computed and an issue asks for the category."""
    result = dismissed(_CCNL, level, None)

    assert notice_paid(result) == []
    asked = {i.code: i.fact for i in result.issues if i.code.startswith("notice")}
    assert asked == {"notice_category_unknown": "category"}


def test_the_qualifica_speciale_is_not_asked_the_category() -> None:
    """The role alone selects the band of the gruppo of E: one month."""
    result = dismissed(_CCNL, "E", None, _QS)

    assert notice_paid(result) == [Decimal("2029.93")]


@pytest.mark.parametrize(
    ("category", "inps"), [(_O, True), (_I, False)], ids=["operaio", "impiegato"]
)
def test_the_inps_pays_the_sickness_of_the_operai_only(
    category: WorkerCategory, inps: bool
) -> None:
    """The INPS indemnity is on the payslip of the operaio of E alone."""
    sick = SicknessEpisode("flu", date(2026, 3, 9), date(2026, 3, 20))

    result = march_run(_CCNL, "E", category, sick)

    assert any(i.item_id.endswith("_inps") for i in result.pay_items) is inps
