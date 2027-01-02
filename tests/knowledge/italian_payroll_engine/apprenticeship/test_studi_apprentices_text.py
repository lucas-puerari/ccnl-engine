"""Studi professionali arts. 28-32 and Allegato B: the apprentices.

Testo ufficiale of April 2026, PDF pages.

- Art. 28 C (p. 62): the pay is a share of the minimi of art. 140, "così come
  indicata nell'allegato B" (pp. 143-144): 70%, 85% and 93% of the level of
  destination in the professionalizzante, 45%, 55% and 65% in the first level,
  40%, 50% and 60% in the alta formazione, by years.
- Tabella 2: 30 months for the Quadri, I and II, 36 for III S, III, IV S and
  IV; art. 30 B (p. 66) leaves V out.
- Art. 31 A (p. 67): no alta formazione for III, IV, IV S and V.  Art. 32 (p.
  69) runs the praticantato of the ordini on the same track.
- Art. 28 I (p. 63): an absence over 30 days moves the end of the training.
- Art. 129 (p. 119): the scatti run "anche agli apprendisti" from the hiring.
- Art. 28 B (p. 61): an end in the prova pays "tutti gli istituti
  contrattuali, compreso il trattamento di fine rapporto".

Minimi of March 2026: I 2,131.39, II 1,856.50, IV 1,595.42, V 1,484.78.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    terminate,
    tfr_quota,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")

_CCNL = "studi-professionali-confprofessioni"
_THREE_YEARS = date(2023, 4, 1)


def _run(
    level: str,
    contract: Apprentice | Permanent,
    *events: WorkEvent,
    **worker: Any,  # noqa: ANN401
) -> PeriodResult:
    fields: dict[str, Any] = {
        "employment_period": EmploymentPeriod(date(2026, 1, 1))
    } | worker
    return commercio_run(
        *events, ccnl_id=_CCNL, level_code=level, contract_type=contract, **fields
    )


@pytest.mark.parametrize(
    ("level", "track", "elapsed", "pay"),
    [
        ("4", "professionalizzante_36", 11, "1116.79"),
        ("4", "professionalizzante_36", 12, "1356.11"),
        ("4", "professionalizzante_36", 24, "1483.74"),
        ("1", "professionalizzante_30", 11, "1491.97"),
        ("1", "professionalizzante_30", 23, "1811.68"),
        ("1", "professionalizzante_30", 29, "1982.19"),
        ("5", "qualifica_diploma", 0, "668.15"),
        ("5", "qualifica_diploma", 12, "816.63"),
        ("5", "qualifica_diploma", 24, "965.11"),
        ("2", "alta_formazione_ricerca", 0, "742.60"),
        ("2", "alta_formazione_ricerca", 12, "928.25"),
        ("2", "alta_formazione_ricerca", 24, "1113.90"),
    ],
)
def test_the_share_of_the_minimo(
    level: str, track: str, elapsed: int, pay: str
) -> None:
    """The month after ``elapsed``, of the level of destination."""
    result = _run(level, Apprentice(months_elapsed=elapsed, track=track))

    assert result.period_gross == Decimal(pay)


@pytest.mark.parametrize(
    ("level", "track"),
    [
        ("5", "professionalizzante_36"),
        ("5", "professionalizzante_30"),
        ("4", "alta_formazione_ricerca"),
        ("3", "alta_formazione_ricerca"),
    ],
)
def test_the_levels_a_track_leaves_out(level: str, track: str) -> None:
    """The run stops."""
    with pytest.raises(OutOfScopeError):
        _run(level, Apprentice(months_elapsed=0, track=track))


@pytest.mark.parametrize(
    ("days", "pay"),
    [((), "1595.42"), ((60,), "1483.74"), ((30,), "1595.42")],
    ids=["none", "60-days", "30-days"],
)
def test_a_long_absence_moves_the_end_of_the_training(
    days: tuple[int, ...], pay: str
) -> None:
    """April 2026, the first month after the 36, with the first scatto."""
    result = _run(
        "4",
        Apprentice(36, track="professionalizzante_36", suspension_days=days),
        month=4,
        employment_period=EmploymentPeriod(_THREE_YEARS),
    )

    assert amounts(result, "base_salary") == [Decimal(pay)]
    assert amounts(result, "seniority") == [Decimal(20)]


def test_an_apprentice_at_part_time() -> None:
    """24 hours of 40, the least art. 28 A admits: 60% of 1,116.79."""
    result = _run(
        "4",
        Apprentice(months_elapsed=0, track="professionalizzante_36"),
        weekly_hours=WeeklyHours(Decimal(24)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert result.period_gross == Decimal("670.07")


@pytest.mark.parametrize(
    ("contract", "waiting", "inps", "firm"),
    [
        (
            Apprentice(months_elapsed=2, track="professionalizzante_36"),
            "128.86",
            "465.32",
            "232.68",
        ),
        (Permanent(), "184.09", "664.74", "332.39"),
    ],
    ids=["apprentice", "qualified"],
)
def test_the_illness_of_an_apprentice(
    contract: Apprentice | Permanent, waiting: str, inps: str, firm: str
) -> None:
    """2 to 27 March, art. 28 L (p. 64): the bands of art. 121 for both.

    Three waiting days whole, then 75% of the pay with INPS for the others:
    1,116.79 / 26 x 3 = 128.86 and 1,595.42 / 26 x 3 = 184.09.
    """
    result = _run(
        "4",
        contract,
        sickness_episode("s", date(2026, 3, 2), date(2026, 3, 27)),
        category=WorkerCategory.IMPIEGATO,
    )
    found = {i.item_id.rsplit("_", 1)[-1]: i.amount for i in result.pay_items}

    assert found["crnz"] == Decimal(waiting)
    assert found["inps"] == Decimal(inps)
    assert found["intg"] == Decimal(firm)


def test_an_end_in_the_probation() -> None:
    """2 to 20 March: a twelfth of each institute and the TFR.

    17 / 26 of 1,116.79 = 730.21; with the two twelfths 916.35, / 13.5 = 67.88.
    """
    worker = Leaver(
        _CCNL,
        "4",
        date(2026, 3, 2),
        contract=Apprentice(months_elapsed=0, track="professionalizzante_36"),
    )
    result = terminate(worker, date(2026, 3, 20), probation_until=date(2026, 5, 1))

    assert amounts(result, "extra_month_thirteenth") == [Decimal("93.07")]
    assert amounts(result, "extra_month_fourteenth") == [Decimal("93.07")]
    assert amounts(result, "leave_ferie") == [Decimal("78.75")]
    assert tfr_quota(result) == Decimal("67.88")
    assert [i for i in result.pay_items if i.kind == "notice_indemnity_item"] == []
