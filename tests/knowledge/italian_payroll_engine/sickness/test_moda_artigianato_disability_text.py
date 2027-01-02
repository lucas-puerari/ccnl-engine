"""Area Chimica/Ceramica artigianato, art. 98: the job of a disabled worker.

Signed text of 16 July 2024 (PDF a42631366ff4, pp. 117-119): the job is kept "mesi
9 per anzianità fino a 5 anni; mesi 12 per anzianità oltre i 5 anni", over 24
months; "il periodo di comporto di cui al presente articolo viene elevato di
ulteriori 90 giorni per i lavoratori con disabilità certificata ai sensi della
Legge n. 68/1999".  Nine months are 274 days and twelve 365: 364 and 455 days.
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("tessile-moda-artigianato-confartigianato")
_DISABLED = frozenset({"certified_disability"})
_LAST = date(2026, 3, 20)


def _illness(
    days: int,
    *,
    hired: int,
    roles: frozenset[str],
    subsector: str = "chimica",
    category: WorkerCategory = WorkerCategory.OPERAIO,
) -> tuple[bool, str]:
    """Pay March 2026 of an illness of ``days`` days that ends on the 20th.

    Returns:
        Whether a day is past the comporto, and the INPS part of the month.
    """
    first = _LAST - timedelta(days=days - 1)
    result = run(
        "regular",
        3,
        ccnl="tessile-moda-artigianato-confartigianato",
        hired=date(hired, 1, 1),
        events=(SicknessEpisode("s", first, _LAST),),
        employment={
            "level_code": "D" if subsector == "ceramica" else "3",
            "category": category,
            "roles": roles,
        },
        employer={"subsector": subsector},
    )
    inps = [str(i.amount) for i in result.pay_items if i.item_id.endswith("_inps")]
    past = any(i.code == "sickness_beyond_comporto" for i in result.issues)
    return past, "".join(inps)


@pytest.mark.parametrize("subsector", ["chimica", "vetro", "concia", "ceramica"])
@pytest.mark.parametrize(
    ("hired", "roles", "kept"),
    [
        (2024, frozenset(), 274),  # nine months
        (2024, _DISABLED, 364),
        (2018, frozenset(), 365),  # twelve, over five years of service
        (2018, _DISABLED, 455),
    ],
)
def test_the_job_is_kept_ninety_days_more(
    subsector: str, hired: int, roles: frozenset[str], kept: int
) -> None:
    """The last day of the job kept, and the first past it."""
    past = [
        _illness(days, hired=hired, roles=roles, subsector=subsector)[0]
        for days in (kept, kept + 1)
    ]
    assert past == [False, True]


def test_the_indemnity_goes_on_while_the_job_is_kept() -> None:
    """364 days to 20 March 2026: INPS starts again on 1 January with the job.

    The month is 1,649.46 and an increment of 12.91: 1,662.37 / 26 x 17 days from
    Monday to Saturday = 1,086.93, of which INPS pays 66.66%.  Without the 90 days
    the job was no longer kept on 1 January and INPS pays nothing.
    """
    assert not _illness(364, hired=2024, roles=frozenset())[1]
    assert _illness(364, hired=2024, roles=_DISABLED)[1] == "724.55"


@pytest.mark.parametrize("category", [WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO])
def test_the_ceramic_clerks_have_the_ninety_days(category: WorkerCategory) -> None:
    """Art. 98 (p. 118): the clerks have the same rules on the job kept."""
    for hired, kept in ((2024, 364), (2018, 455)):
        past = [
            _illness(
                days,
                hired=hired,
                roles=_DISABLED,
                subsector="ceramica",
                category=category,
            )[0]
            for days in (kept, kept + 1)
        ]
        assert past == [False, True]
