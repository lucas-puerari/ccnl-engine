"""Area Tessile/Moda, Chimica/Ceramica artigianato, art. 65: the maternity top-up.

Signed text of 16 July 2024 (PDF a42631366ff4, pp. 86-87): "durante il periodo di
astensione obbligatoria dal lavoro, e comunque per un periodo di 5 mesi [...] fino a
garantire il 100% della retribuzione di fatto netta mensile"; chimica "durante il
periodo di assenza obbligatoria", the whole of it; ceramica "per i primi 5 mesi di
assenza, sempre che l'assenza complessiva per maternità successiva alla data del
parto non superi i 7 mesi".

A leave from 1 June to 30 November 2026, the pay of September.  INPS pays 80% of
the month with the rateo of the thirteenth, and the part of the net target it covers
is that amount in cents over 0.9056 (9.19% INPS, 0.25% FSBA for 20 employees):

- level 3, 1,551.03 x 13 / 12 x 80% = 1,344.23, over 0.9056 1,484.35; 66.68;
- chimica level 3, 1,649.46: 1,429.53, 1,578.54; 70.92;
- concia level 3s, 1,699.03: 1,472.49, 1,625.98; 73.05;
- ceramica level D, 1,621.73: 1,405.50, 1,552.01; 69.72.

November is the sixth month: INPS alone, and in the chimica still the top-up, on
1,716.46: 1,487.60, 1,642.67; 73.79 (concia 1,768.42: 1,532.63, 1,692.39; 76.03).
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("tessile-moda-artigianato-confartigianato")


def _month(
    subsector: str | None, month: int, *, long_absence: bool | None = None
) -> PeriodResult:
    leave = MaternityLeaveEvent(
        date(2026, 6, 1),
        date(2026, 11, 30),
        long_absence_after_birth=long_absence,
    )
    return run(
        "regular",
        month,
        ccnl="tessile-moda-artigianato-confartigianato",
        events=(leave,),
        employment={
            "level_code": {"ceramica": "D", "concia": "3s"}.get(subsector or "", "3"),
            "category": WorkerCategory.OPERAIO,
        },
        employer={"subsector": subsector},
    )


def _lines(result: PeriodResult) -> dict[str, str]:
    return {
        i.item_id.rsplit("_", 1)[-1]: str(i.amount)
        for i in result.pay_items
        if "_evt" in i.item_id
    }


@pytest.mark.parametrize(
    ("subsector", "inps", "top_up", "sixth"),
    [
        (None, "1344.23", "66.68", None),
        ("chimica", "1429.53", "70.92", "73.79"),
        ("vetro", "1429.53", "70.92", "73.79"),
        ("concia", "1472.49", "73.05", "76.03"),
        ("ceramica", "1405.50", "69.72", None),
    ],
)
def test_the_net_pay_is_whole(
    subsector: str | None, inps: str, top_up: str, sixth: str | None
) -> None:
    """Five months, or the whole compulsory leave in the chimica."""
    september = _lines(_month(subsector, 9))
    assert (september["inps"], september["intg"]) == (inps, top_up)
    assert _lines(_month(subsector, 11)).get("intg") == sixth


_ASSUMED = "maternity_absence_after_birth_assumed"


@pytest.mark.parametrize(
    ("long_absence", "top_up", "asked"),
    [(None, "69.72", True), (False, "69.72", False), (True, None, False)],
)
def test_the_ceramica_tops_up_seven_months_after_the_birth_at_most(
    *, long_absence: bool | None, top_up: str | None, asked: bool
) -> None:
    """Art. 65 p. 87: a longer absence has the 1,405.50 of INPS alone."""
    result = _month("ceramica", 9, long_absence=long_absence)
    found = _lines(result)
    assert (found["inps"], found.get("intg")) == ("1405.50", top_up)
    assert any(issue.code == _ASSUMED for issue in result.issues) == asked


def test_the_other_sectors_have_no_such_limit() -> None:
    """Art. 65 p. 86: the textile top-up whatever the absence after the birth."""
    result = _month(None, 9, long_absence=True)
    assert _lines(result)["intg"] == "66.68"
    assert all(issue.code != _ASSUMED for issue in result.issues)
