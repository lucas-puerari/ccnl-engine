"""Chimica affini PMI (CCNL 17 December 2009): what the Concia has elsewhere.

Note 1 of arts. 16 (PDF p. 136), 21 (p. 149) and 63 (p. 266): "Per il settore concia
vedi allegato n. 10 del CCNL 5 ottobre 2006 da riportare in sede di stampa del
presente ccnl".  No text held prints the annex.  The tables of the minimi are of
"Chimica, Concia e Settori accorpati" together.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from ccnl_engine.errors import CcnlEngineError, InvalidInputError
from ccnl_engine.events import PieceworkEvent
from tests.knowledge.ccnl_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(
    _run, 9, ccnl="chimica-affini-pmi-unionchimica", level="B", hired=date(2026, 1, 1)
)
_DISCONTINUOUS = frozenset({"discontinuo"})
_NOTICE = "role_week_subsector_unstated"


def test_the_discontinuous_worker_of_the_concia_is_refused() -> None:
    """The error names the annex."""
    with pytest.raises(
        InvalidInputError, match="annex 10 of the CCNL of 5 October 2006"
    ) as refused:
        run(roles=_DISCONTINUOUS, subsector="concia")

    assert refused.value.field == "Employment.roles"


@pytest.mark.parametrize(
    ("roles", "subsector", "noticed"),
    [
        (_DISCONTINUOUS, None, 1),
        (_DISCONTINUOUS, "coibentazione", 0),
        (frozenset(), None, 0),
        (frozenset(), "concia", 0),
    ],
)
def test_who_states_no_sector_is_told(
    roles: frozenset[str], subsector: str | None, noticed: int
) -> None:
    """The pay of the month is the same, 1,830.43; the notice names the annex."""
    month = run(roles=roles, subsector=subsector)
    (minimo,) = [i for i in month.pay_items if i.kind == "base_salary_earning"]
    notices = [i for i in month.issues if i.code == _NOTICE]

    assert minimo.amount == Decimal("1830.43")
    assert [n.blocks for n in notices] == [False] * noticed
    assert all("annex 10" in n.message for n in notices)


@pytest.mark.parametrize(
    ("subsector", "ended", "limits"),
    [
        ("concia", None, {"concia_tfr_base"}),
        ("concia", date(2026, 9, 30), {"concia_tfr_base", "concia_ferie"}),
        (None, date(2026, 9, 30), set()),
    ],
)
def test_the_run_of_a_tannery_says_what_the_annex_may_change(
    subsector: str | None, ended: date | None, limits: set[str]
) -> None:
    """The TFR base every month, the days of ferie when they are settled."""
    month = run(subsector=subsector, ended=ended)
    named = {
        limit.id.split("/")[1] for limit in month.limitations if "concia" in limit.id
    }

    assert named == limits


@pytest.mark.parametrize("roles", [frozenset(), _DISCONTINUOUS])
@pytest.mark.parametrize(
    ("subsector", "noticed"),
    [(None, 1), ("chimica", 0), ("coibentazione", 0)],
)
def test_who_states_the_sector_sees_no_notice(
    roles: frozenset[str], subsector: str | None, noticed: int
) -> None:
    """Once a run, it names the field and the annex, and the pay is the same."""
    month = run(roles=roles, subsector=subsector)
    notices = [i for i in month.issues if i.code == "subsector_default"]

    assert month.period_gross == run(roles=roles, subsector="chimica").period_gross
    assert [n.blocks for n in notices] == [False] * noticed
    assert all("EmployerProfile.subsector" in n.message for n in notices)
    assert all("annex 10 of the CCNL of 5 October 2006" in n.message for n in notices)


def test_a_tannery_that_states_its_sector_sees_no_notice() -> None:
    """It has the limitations of its own."""
    month = run(subsector="concia")

    assert "subsector_default" not in {i.code for i in month.issues}


def test_the_hours_of_piecework_are_refused() -> None:
    """Art. 28 (p. 169): the 5% is of a minimo less a contingenza not held."""
    with pytest.raises(CcnlEngineError, match=r"art\. 19 of the CCNL of 14 May 1994"):
        run(PieceworkEvent(date(2026, 9, 10), Decimal(8), Decimal(4)))
