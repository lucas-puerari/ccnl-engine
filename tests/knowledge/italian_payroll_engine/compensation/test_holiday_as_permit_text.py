"""The holiday on a Sunday taken as a permit, in the CCNLs that say so.

Cooperative sociali art. 60 (PDF p. 97), for 4 November only: "Su richiesta
anticipata del lavoratore e compatibilmente con le esigenze di servizio la
direzione aziendale potrà concedere in sostituzione della retribuzione
aggiuntiva di cui al presente comma il corrispondente permesso retribuito".

FISM art. 65 (PDF p. 44): 4 November and the holidays on a Sunday "vengono
retribuite con un 26mo della retribuzione globale oltre la normale
retribuzione o, su richiesta del lavoratore, con permessi retribuiti".

Formazione professionale art. 41 c. 1 (PDF p. 50): "sono retribuite nella
misura di una giornata lavorativa o, a richiesta del lavoratore, trasformate
in giornate di riposo compensativo o collocate nella Banca delle ore".

Autorimesse art. 25 (PDF p. 51) gives for 4 November "un importo pari a 1/26
della retribuzione globale mensile, o una giornata di riposo compensativo" and
does not say who chooses: the run pays it.

In 2026 the first Sunday of November is the 1st: Ognissanti and 4 November
are two days of pay.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.facts.inputs import PeriodFacts
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

_FISM = "scuole-materne-fism"
_FORMAZIONE = "formazione-professionale"
_COOP = "cooperative-sociali"


def _paid(
    slug: str, level: str, *permits: str, rest: Weekday = Weekday.SUNDAY
) -> list[str]:
    # FISM: a hire later than its salario di anzianità
    hired = date(2024 if slug == _FISM else 2020, 1, 1)
    result = commercio_run(
        month=11,
        facts=PeriodFacts(holidays_as_permit=permits),
        ccnl_id=slug,
        employment_period=EmploymentPeriod(hired),
        level_code=level,
        weekly_rest_day=rest,
    )
    return [str(amount) for amount in amounts(result, "sunday_holiday")]


@pytest.mark.parametrize(
    ("slug", "level", "permits", "paid"),
    [
        (_COOP, "C1", (), ["123.15"]),
        (_COOP, "C1", ("11-04",), ["61.58"]),
        (_FISM, "IV", (), ["122.50"]),
        (_FISM, "IV", ("11-01",), ["61.25"]),
        (_FISM, "IV", ("11-01", "11-04"), []),
        (_FORMAZIONE, "V", (), ["162.51"]),
        (_FORMAZIONE, "V", ("11-04",), ["81.26"]),
        (_FORMAZIONE, "V", ("11-01", "11-04"), []),
    ],
)
def test_the_permit_takes_the_place_of_the_day(
    slug: str, level: str, permits: tuple[str, ...], paid: list[str]
) -> None:
    """Each holiday swapped takes off one 26th of the monthly pay."""
    assert _paid(slug, level, *permits) == paid


def test_cooperative_sociali_swaps_4_november_alone() -> None:
    """Art. 60 speaks of the "festività nazionale del 4 novembre"."""
    with pytest.raises(InvalidInputError, match="11-01 is not a holiday"):
        _paid(_COOP, "C1", "11-01")


def test_autorimesse_does_not_say_who_chooses() -> None:
    """Resting on Wednesday 4 November the worker is paid the 26th, 87.68."""
    assert _paid("autorimesse-ic35", "C1", rest=Weekday.WEDNESDAY) == ["87.68"]
    with pytest.raises(InvalidInputError, match="11-04 is not a holiday"):
        _paid("autorimesse-ic35", "C1", "11-04", rest=Weekday.WEDNESDAY)
