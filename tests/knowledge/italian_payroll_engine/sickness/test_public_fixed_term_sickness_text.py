"""Sick pay of fixed-term public staff: ministries, local authorities, health.

Ministries, c246097 art. 30(1)(b1)-(b4), p. 44: the days of D.L. 463/1983 art. 5
within eighteen months, bands in proportion to them, the first two months whole,
nothing after the term. Therapies and causes of service follow the clauses of the
permanent staff: c246097 art. 27, p. 38, and c84769 art. 39, p. 45; local
authorities 2022-2024 art. 52(1)(b), p. 71, with arts. 29 and 30; public health
2022-2024 art. 51 c. 1, p. 74, with art. 41 c. 1, p. 61, and art. 42 c. 1, p. 62.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

_LEVELS = {
    "sanita-aran": "PROFESSIONISTI",
    "funzioni-locali-aran": "ISTRUTTORI",
    "funzioni-centrali-aran": "ASSISTENTI",
}


def _month(agreement: str, month: int, term: date, episode: SicknessEpisode) -> Decimal:
    """Pay a month of an illness of a worker hired for a term.

    Returns:
        The gross of the month.
    """
    result = commercio_run(
        episode,
        month=month,
        ccnl_id=agreement,
        level_code=_LEVELS[agreement],
        contract_type=FixedTerm(term_ends_on=term),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )
    return gross_before_public_tfr(result, paid=True)


@pytest.mark.census("funzioni-centrali-aran")
@pytest.mark.parametrize(
    ("month", "worked", "paid"),
    [
        pytest.param(6, 365, "1834.56", id="whole"),
        pytest.param(7, 365, "1669.45", id="from-the-fourth-of-july"),
        pytest.param(10, 365, "917.28", id="half"),
        pytest.param(2, 60, "1834.56", id="first-two-months"),
        pytest.param(4, 60, "0.00", id="past-the-days-worked"),
    ],
)
def test_ministries_bands_follow_the_days_worked(
    month: int, worked: int, paid: str
) -> None:
    """Ill from 2 January 2026, term at the end of the year, 1,834.56 a month.

    365 days worked pay 365 days: 9/18 are 182.5, whole up to 3 July; 3/18 are
    60.8 at 90%, up to 1 September; then 50%. July: (3 + 27 x 0.9) / 30 of the
    month = 1,669.45. October: 917.28. With 60 days worked the first two months
    are whole when the certificate is short of two months (2016-2018 art. 55(1)(b),
    p. 62); nothing is paid in April, after the 60 paid days.
    """
    last = date(2026, month + 1, 1) if month < 12 else date(2027, 1, 1)
    illness = SicknessEpisode(
        "term",
        date(2026, 1, 2),
        date.fromordinal(last.toordinal() - 1),
        prior_worked_days=worked,
    )
    assert _month(
        "funzioni-centrali-aran", month, date(2026, 12, 31), illness
    ) == Decimal(paid)


@pytest.mark.census("funzioni-centrali-aran")
@pytest.mark.parametrize(
    ("start", "amount"),
    [pytest.param(6, "1767.29", id="old"), pytest.param(7, "1834.56", id="new")],
)
def test_ministries_full_pay_floor_changes_in_august(start: int, amount: str) -> None:
    """2016-2018 art. 55(1)(b), p. 62; 2025-2027 art. 30(1)(b3), p. 44.

    This is a long absence. With 90 paid days the old full band is 45 days.
    Starting August 6, September has 19 full days and 11 at 90%: 1,834.56/30
    times (19 + 11 x .90) = 1,767.29. An August 7 start gets the new floor;
    all of September is paid at 100%, 1,834.56.
    """
    episode = SicknessEpisode(
        "term", date(2026, 8, start), date(2026, 10, 31), prior_worked_days=90
    )
    assert _month("funzioni-centrali-aran", 9, date(2026, 12, 31), episode) == Decimal(
        amount
    )


@pytest.mark.parametrize(
    ("agreement", "ordinary", "protected"),
    [
        pytest.param(
            "sanita-aran",
            "2107.37",
            "2174.27",
            marks=pytest.mark.census("sanita-aran"),
            id="public-health",
        ),
        pytest.param(
            "funzioni-locali-aran",
            "1736.05",
            "2051.69",
            marks=pytest.mark.census("funzioni-locali-aran"),
            id="local-authorities",
        ),
        pytest.param(
            "funzioni-centrali-aran",
            "1528.80",
            "1834.56",
            marks=pytest.mark.census("funzioni-centrali-aran"),
            id="ministries",
        ),
    ],
)
@pytest.mark.parametrize("kind", ["ordinary", "therapy", "service"])
def test_therapy_and_service_cause_keep_the_whole_pay(
    agreement: str, ordinary: str, protected: str, kind: str
) -> None:
    """Ill up to 10 March 2026 of a worker hired on 1 January 2025 for two years.

    365 days worked, ill from 1 April 2025: 1 to 10 March are the days 335 to
    344. Ministries and local authorities put the bands in proportion to the
    days paid, 9/18 and 3/18 of 365, so March is at 50%: ten thirtieths of
    1,834.56, half lost, leave 1,528.80; eight of the 26 days of 2,051.69, half
    lost, 1,736.05. Public health puts them in proportion to the contract, over
    eighteen months, so whole to the day 270 and 90% to the day 360: eight of
    the 26 days of 2,174.27, a tenth lost, leave 2,107.37.
    """
    day = date(2026, 3, 10)
    first = date(2025, 4, 1) if kind != "therapy" else day
    illness = SicknessEpisode(
        "term",
        first,
        day,
        prior_worked_days=365,
        service_cause=kind == "service",
        serious_illness=kind == "therapy",
        excluded_comporto_days=(day,) if kind == "therapy" else (),
    )
    paid = _month(agreement, 3, date(2026, 12, 31), illness)
    assert paid == Decimal(ordinary if kind == "ordinary" else protected)


@pytest.mark.parametrize(
    "agreement",
    [
        pytest.param(name, marks=pytest.mark.census(name))
        for name in (
            "dirigenza-sanitaria-area-sanita-aran",
            "dirigenza-sanitaria-medico-veterinaria-aran",
        )
    ],
)
@pytest.mark.parametrize("kind", ["therapy", "service"])
def test_health_managers_keep_the_whole_pay_too(agreement: str, kind: str) -> None:
    """2019-2021 art. 85 c. 1 b), pp. 120-121, with arts. 39 and 40, pp. 68-69.

    The criteria of the permanent staff stand for a term: a therapy day and an
    illness due to service leave the month as without the illness.
    """
    day = date(2026, 3, 10)
    illness = SicknessEpisode(
        "term",
        day if kind == "therapy" else date(2025, 4, 1),
        day,
        prior_worked_days=365,
        service_cause=kind == "service",
        serious_illness=kind == "therapy",
        excluded_comporto_days=(day,) if kind == "therapy" else (),
    )
    sick, well = (
        commercio_run(
            *events,
            ccnl_id=agreement,
            level_code="DIRIGENTE",
            roles=frozenset({"incarico_professionale"}),
            contract_type=FixedTerm(term_ends_on=date(2026, 12, 31)),
            employment_period=EmploymentPeriod(date(2025, 1, 1)),
        ).paid_gross
        for events in ((illness,), ())
    )
    assert sick == well
