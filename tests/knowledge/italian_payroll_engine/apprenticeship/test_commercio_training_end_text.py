"""Commercio Confcommercio arts. 50, 53 and 54, the end of the training.

- art. 50 (2026 text, PDF p. 72): "La malattia, l'infortunio o altre cause di
  sospensione involontaria del rapporto superiore a 30 giorni consecutivi
  comportano la proroga del termine di scadenza"; at the end of the training
  either party gives "un preavviso scritto pari a 30 giorni";
- art. 53 (PDF p. 75): the ROL at 50% from half the training;
- art. 54 (PDF p. 75): the pay of the level reached at the end; for
  destination VI, "al settimo livello per la prima metà".

An apprentice to level IV hired on 1 April 2023 ends the 36 months on 31
March 2026.  In April 2026 he is paid at IV with one scatto, 1,802.34 (1,257.46
+ 524.22 + 20.66); after 60 days of illness the end is 30 May and April pays
level V, 1,678.31 (1,136.07 + 521.94 + 20.30); after 30 days, not "superiore a
30", IV again.  The clause moves the end only: month 18 pays one level below
with any illness.

Dismissed at the end, the 30 days of notice at level V are 1,658.01 (no
scatto yet) and its ratei of the 13th and 14th, 1,658.01 x 14 / 12 =
1,934.35.

Destination VI: the seventh level in month 11, the sixth in month 12.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.period.results import PeriodResult  # noqa: TC001
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

_HIRED = date(2023, 4, 1)
_TRACK = "livelli_2_5"


def _pay(result: PeriodResult) -> Decimal:
    """Return the monthly pay: the minimo, the contingenza and the scatti.

    Returns:
        Their sum.
    """
    return sum(
        (
            amount
            for prefix in ("base_salary", "seniority", "allowance_CONTINGENZA")
            for amount in amounts(result, prefix)
        ),
        Decimal(0),
    )


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("days", "pay"),
    [((), "1802.34"), ((60,), "1678.31"), ((30,), "1802.34"), ((20, 20), "1802.34")],
    ids=["none", "60-days", "30-days", "20-and-20"],
)
def test_a_long_illness_moves_the_end_of_the_training(
    days: tuple[int, ...], pay: str
) -> None:
    """April 2026, the first month after the 36."""
    result = commercio_run(
        month=4,
        contract_type=Apprentice(36, track=_TRACK, suspension_days=days),
        employment_period=EmploymentPeriod(_HIRED, None),
    )

    assert _pay(result) == Decimal(pay)


@pytest.mark.census("commercio-confcommercio")
def test_the_end_of_the_training_needs_the_suspensions() -> None:
    """After the 36 months an unstated illness could keep the lower level."""
    with pytest.raises(MissingRequiredFactError, match="training end"):
        commercio_run(
            month=4,
            contract_type=Apprentice(36, track=_TRACK),
            employment_period=EmploymentPeriod(_HIRED, None),
        )


@pytest.mark.census("commercio-confcommercio")
def test_the_halfway_step_does_not_move() -> None:
    """Month 18 at level V, with 60 days of illness or without."""
    pays = {
        _pay(
            commercio_run(
                month=4,
                contract_type=Apprentice(18, track=_TRACK, suspension_days=days),
                employment_period=EmploymentPeriod(date(2024, 10, 1), None),
            )
        )
        for days in ((), (60,))
    }

    assert pays == {Decimal("1658.01")}


@pytest.mark.census("commercio-confcommercio")
def test_the_notice_at_the_end_of_the_training() -> None:
    """30 days of the level paid, with the ratei: 1,934.35."""
    end = date(2026, 3, 31)
    result = commercio_run(
        NoticeIndemnityEvent(end),
        contract_type=Apprentice(35, track=_TRACK, training_ends_on=end),
        employment_period=EmploymentPeriod(
            _HIRED, end, ended_by=TerminationCause.DISMISSAL, just_cause=False
        ),
    )

    assert [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")] == [
        Decimal("1934.35")
    ]


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("months", "level"), [(11, "7"), (12, "6"), (23, "6")], ids=["11", "12", "23"]
)
def test_the_sixth_level_is_paid_from_half_the_training(
    months: int, level: str
) -> None:
    """The seventh "per la prima metà" of the 24 months, then the sixth."""
    period = EmploymentPeriod(date(2025, 1, 1), None)
    apprentice = commercio_run(
        level_code="6",
        contract_type=Apprentice(months, track="livello_6"),
        employment_period=period,
    )

    assert _pay(apprentice) == _pay(
        commercio_run(level_code=level, employment_period=period)
    )
